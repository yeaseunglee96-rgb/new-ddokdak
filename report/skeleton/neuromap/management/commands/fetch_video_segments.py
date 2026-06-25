import json

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from neuromap.models import Concept, VideoSegment
from neuromap.taxonomy import CONCEPTS, classify_script_chunk

DEFAULT_PLAYLIST = "https://www.youtube.com/playlist?list=PLolOdz0YW97_yn4kKAh85K2nVyKe12gYZ"
WINDOW_SECONDS = 45  # 자막을 이 길이로 묶어서 한 구간으로 본다


class Command(BaseCommand):
    help = (
        "지정한 유튜브 재생목록의 영상 목록을 가져오고(yt-dlp), 영상별 한국어 자막을"
        "(youtube-transcript-api) 구간으로 묶어 매크로 개념에 키워드 매칭해 VideoSegment로 저장한다. "
        "--export-json을 주면 DB에 쓰지 않고 결과를 JSON 파일로만 내보낸다 (다른 컴퓨터에서 돌리고 "
        "결과만 가져올 때 — IP 차단을 우회하는 용도)."
    )

    def add_arguments(self, parser):
        parser.add_argument("--playlist", default=DEFAULT_PLAYLIST)
        parser.add_argument("--window", type=int, default=WINDOW_SECONDS)
        parser.add_argument("--min-score", type=int, default=2)
        parser.add_argument("--export-json", default=None, help="이 경로로 결과를 JSON으로 내보내고(DB에는 쓰지 않음)")

    def handle(self, *args, **options):
        try:
            import yt_dlp
            from youtube_transcript_api import YouTubeTranscriptApi
            from youtube_transcript_api._errors import (
                TranscriptsDisabled,
                NoTranscriptFound,
                RequestBlocked,
                VideoUnplayable,
            )
        except ImportError as exc:
            raise CommandError(
                "youtube-transcript-api / yt-dlp 가 설치되어 있지 않습니다. "
                "venv에서 `pip install youtube-transcript-api yt-dlp` 를 먼저 실행하세요."
            ) from exc

        export_path = options["export_json"]
        videos = self._fetch_playlist_videos(yt_dlp, options["playlist"])
        self.stdout.write(self.style.SUCCESS(f"재생목록에서 영상 {len(videos)}개 확인"))

        # export 모드에서는 DB를 전혀 안 건드리므로, 유효한 concept key인지도 DB 대신
        # taxonomy.CONCEPTS(순수 데이터, DB 필요 없음)로 확인한다.
        valid_keys = set(CONCEPTS.keys())
        concepts_by_key = None if export_path else {c.key: c for c in Concept.objects.all()}

        transcript_api = YouTubeTranscriptApi()
        total_segments = 0
        concept_hit_counts: dict[str, int] = {}
        exported_rows: list[dict] = []

        for video in videos:
            try:
                transcript = transcript_api.fetch(video["id"], languages=["ko", "ko-KR"])
            except (TranscriptsDisabled, NoTranscriptFound, VideoUnplayable):
                self.stdout.write(self.style.WARNING(f"자막 없음(또는 비공개/재생불가), 건너뜀: {video['title']}"))
                continue
            except RequestBlocked:
                # YouTube가 이 IP의 자막 요청을 일시적으로 막은 상태. 남은 영상도 똑같이
                # 막힐 게 뻔하니 계속 시도해서 시간 낭비하지 않고, 지금까지 처리된 결과는
                # (영상 단위로 이미 커밋/수집됐으므로) 그대로 둔 채 여기서 멈춘다.
                self.stdout.write(
                    self.style.ERROR(
                        "YouTube가 이 IP의 자막 요청을 막았습니다(너무 많은 요청). "
                        "잠시 후(보통 몇 분~몇십 분) 다시 시도하세요. 지금까지 처리된 영상은 보존됩니다."
                    )
                )
                break
            except Exception as exc:  # noqa: BLE001 - 외부 API 호출, 어떤 예외든 한 영상만 건너뛰고 계속
                self.stdout.write(self.style.WARNING(f"자막 가져오기 실패({exc}), 건너뜀: {video['title']}"))
                continue

            windows = self._chunk_transcript(transcript.to_raw_data(), options["window"])
            segments_to_create = []
            rows_for_video = []
            for start_seconds, end_seconds, text in windows:
                result = classify_script_chunk(text, min_score=options["min_score"])
                if result is None:
                    continue
                concept_key, score, label = result
                if concept_key not in valid_keys:
                    continue

                row = {
                    "concept_key": concept_key,
                    "video_id": video["id"],
                    "video_title": video["title"],
                    "start_seconds": int(start_seconds),
                    "end_seconds": int(end_seconds),
                    "text": text,
                    "score": score,
                    "label": label,
                }
                rows_for_video.append(row)
                total_segments += 1
                concept_hit_counts[concept_key] = concept_hit_counts.get(concept_key, 0) + 1

                if not export_path:
                    segments_to_create.append(
                        VideoSegment(
                            concept=concepts_by_key[concept_key],
                            video_id=row["video_id"],
                            video_title=row["video_title"],
                            start_seconds=row["start_seconds"],
                            end_seconds=row["end_seconds"],
                            text=row["text"],
                            score=row["score"],
                            label=row["label"],
                        )
                    )

            if export_path:
                exported_rows.extend(rows_for_video)
            else:
                # 이 영상의 자막을 성공적으로 받아 새로 분류한 뒤에만 옛 데이터를 지운다 — 자막
                # 요청이 막혀서 통째로 실패하는 경우에도 이전에 받아둔 영상들의 데이터는 보존된다.
                with transaction.atomic():
                    VideoSegment.objects.filter(video_id=video["id"]).delete()
                    VideoSegment.objects.bulk_create(segments_to_create)

            self.stdout.write(f"  {video['title']}: 구간 {len(windows)}개 중 {len(rows_for_video)}개 매칭")

        if export_path:
            with open(export_path, "w", encoding="utf-8") as f:
                json.dump(exported_rows, f, ensure_ascii=False, indent=2)
            self.stdout.write(self.style.SUCCESS(f"{export_path} 에 {len(exported_rows)}개 구간 내보내기 완료"))
        else:
            self.stdout.write(self.style.SUCCESS(f"VideoSegment 적재 완료: {total_segments}개, 매칭된 개념 {len(concept_hit_counts)}개"))

        uncovered = sorted(valid_keys - set(concept_hit_counts.keys()))
        if uncovered:
            names = [CONCEPTS[k][0] for k in uncovered]
            self.stdout.write(self.style.WARNING(f"이 영상들로는 매칭 안 된 개념 {len(uncovered)}개: {', '.join(names[:10])}{' ...' if len(names) > 10 else ''}"))

    def _fetch_playlist_videos(self, yt_dlp, playlist_url: str) -> list[dict]:
        # extract_flat은 영상 ID만 가볍게 가져오기 위한 것 — 이 모드로 받은 title은
        # YouTube가 내려주는 자동 번역(영어) 제목일 때가 있어서, 제목은 영상별로
        # 한 번 더 정식 extract_info를 호출해 원래(한국어) 제목으로 덮어쓴다.
        flat_opts = {"extract_flat": True, "quiet": True, "skip_download": True}
        with yt_dlp.YoutubeDL(flat_opts) as ydl:
            info = ydl.extract_info(playlist_url, download=False)
        entries = [e for e in (info.get("entries") or []) if e.get("id")]

        full_opts = {"quiet": True, "skip_download": True, "extract_flat": False}
        videos = []
        with yt_dlp.YoutubeDL(full_opts) as ydl:
            for e in entries:
                video_id = e["id"]
                try:
                    full_info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False)
                    title = full_info.get("title") or e.get("title") or video_id
                except Exception:  # noqa: BLE001 - 제목 보강은 best-effort, 실패하면 flat 제목으로 대체
                    title = e.get("title") or video_id
                videos.append({"id": video_id, "title": title})
        return videos

    def _chunk_transcript(self, raw_segments: list[dict], window_seconds: int) -> list[tuple[float, float, str]]:
        """자막 항목(평균 3~6초)을 window_seconds 길이의 구간으로 묶어 텍스트를 합친다.

        end(실제 구간이 끝나는 시각)도 같이 반환 — 임베드 플레이어를 그 구간에서만
        재생하고 멈추게 하려면(YouTube embed의 start/end 파라미터) 필요하다.
        """
        windows: list[tuple[float, float, str]] = []
        cur_texts: list[str] = []
        cur_start: float | None = None
        cur_end = 0.0

        for seg in raw_segments:
            if cur_start is None:
                cur_start = seg["start"]
            cur_texts.append(seg["text"])
            cur_end = seg["start"] + seg["duration"]
            if cur_end - cur_start >= window_seconds:
                windows.append((cur_start, cur_end, " ".join(cur_texts)))
                cur_texts, cur_start = [], None

        if cur_texts and cur_start is not None:
            windows.append((cur_start, cur_end, " ".join(cur_texts)))

        return windows
