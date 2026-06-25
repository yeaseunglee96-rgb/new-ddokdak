import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from neuromap.models import Concept, VideoSegment


class Command(BaseCommand):
    help = (
        "fetch_video_segments --export-json 로 다른 컴퓨터에서 만든 JSON 결과 파일을 읽어 "
        "VideoSegment로 적재한다 (IP 차단 때문에 이 컴퓨터에서 직접 못 받아올 때 쓰는 경로)."
    )

    def add_arguments(self, parser):
        parser.add_argument("path", help="fetch_video_segments --export-json 으로 만든 JSON 파일 경로")

    def handle(self, *args, **options):
        path = Path(options["path"]).resolve()
        if not path.is_file():
            raise CommandError(f"파일을 찾을 수 없습니다: {path}")

        with path.open(encoding="utf-8") as f:
            data = json.load(f)

        # standalone_fetch_video_segments.py(resume 지원 버전)는 {"processed_video_ids": [...],
        # "rows": [...]} 형식으로 저장한다. 예전 버전이 만든 단순 배열 형식도 그대로 지원한다.
        rows = data["rows"] if isinstance(data, dict) else data

        concepts_by_key = {c.key: c for c in Concept.objects.all()}
        video_ids = {row["video_id"] for row in rows}

        created = 0
        skipped_unknown_concept = 0

        with transaction.atomic():
            VideoSegment.objects.filter(video_id__in=video_ids).delete()
            segments = []
            for row in rows:
                concept = concepts_by_key.get(row["concept_key"])
                if concept is None:
                    skipped_unknown_concept += 1
                    continue
                segments.append(
                    VideoSegment(
                        concept=concept,
                        video_id=row["video_id"],
                        video_title=row["video_title"],
                        start_seconds=row["start_seconds"],
                        end_seconds=row["end_seconds"],
                        text=row["text"],
                        score=row["score"],
                        label=row["label"],
                    )
                )
                created += 1
            VideoSegment.objects.bulk_create(segments)

        self.stdout.write(self.style.SUCCESS(f"{path.name} -> VideoSegment {created}개 적재 (영상 {len(video_ids)}개)"))
        if skipped_unknown_concept:
            self.stdout.write(
                self.style.WARNING(f"concept_key가 이 프로젝트의 taxonomy와 안 맞아 건너뛴 행 {skipped_unknown_concept}개")
            )
