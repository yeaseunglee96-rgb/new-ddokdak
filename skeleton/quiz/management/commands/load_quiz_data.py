import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from graph.models import Concept
from quiz.models import QuizOption, QuizQuestion


DEFAULT_QUIZ_FILE = (
    settings.BASE_DIR.parent / "DB" / "ddokdi_quiz_corrected_1_600.json"
)


class Command(BaseCommand):
    help = "검증된 600문항 JSON을 QuizQuestion/QuizOption에 중복 없이 적재합니다."

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            default=str(DEFAULT_QUIZ_FILE),
            help=f"퀴즈 JSON 파일 경로 (기본값: {DEFAULT_QUIZ_FILE})",
        )
        parser.add_argument(
            "--reset",
            action="store_true",
            help="적재 전에 기존 퀴즈 문항/선택지/풀이이력(QuizAttempt/QuizOption/QuizQuestion)을 모두 삭제합니다.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        path = Path(options["file"]).resolve()
        if not path.is_file():
            raise CommandError(f"퀴즈 JSON 파일을 찾을 수 없습니다: {path}")

        if options["reset"]:
            from quiz.models import QuizAttempt

            attempts = QuizAttempt.objects.count()
            questions_count = QuizQuestion.objects.count()
            QuizAttempt.objects.all().delete()
            QuizOption.objects.all().delete()
            QuizQuestion.objects.all().delete()
            self.stdout.write(
                self.style.WARNING(
                    f"초기화: 기존 문항 {questions_count}개, 풀이이력 {attempts}건 삭제 완료"
                )
            )

        try:
            with path.open(encoding="utf-8-sig") as file:
                questions = json.load(file)
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise CommandError(f"퀴즈 JSON을 읽을 수 없습니다: {exc}") from exc

        if not isinstance(questions, list):
            raise CommandError("퀴즈 JSON의 최상위 데이터는 배열이어야 합니다.")

        created = 0
        skipped = 0

        for position, item in enumerate(questions, start=1):
            self._validate_question(item, position)

            number = item["id"]
            if QuizQuestion.objects.filter(number=number).exists():
                skipped += 1
                continue

            vulnerability = item["vulnerability_analysis"]
            weakness = vulnerability["weakness"]
            concept, _ = Concept.objects.get_or_create(
                name=weakness,
                defaults={
                    "category": item["category"],
                    "description": vulnerability["feedback"],
                },
            )

            source = item.get("source") or {}
            question = QuizQuestion.objects.create(
                number=number,
                category=item["category"],
                type=item["type"],
                level=item["level"],
                question=item["question"],
                answer_index=item["answer"],
                source_name=source.get("name", ""),
                source_type=source.get("type", ""),
                source_detail=source.get("detail", ""),
                explanation=item["explanation"],
                weakness=weakness,
                feedback=vulnerability["feedback"],
                concept=concept,
            )

            QuizOption.objects.bulk_create(
                [
                    QuizOption(
                        question=question,
                        order=index,
                        content=option["content"],
                        is_correct=option["is_correct"],
                    )
                    for index, option in enumerate(item["options"], start=1)
                ]
            )
            created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"퀴즈 적재 완료: 신규 {created}문항, 중복 제외 {skipped}문항, "
                f"전체 {QuizQuestion.objects.count()}문항"
            )
        )

    def _validate_question(self, item, position):
        required = {
            "id",
            "category",
            "type",
            "level",
            "question",
            "options",
            "answer",
            "explanation",
            "vulnerability_analysis",
        }
        if not isinstance(item, dict) or not required.issubset(item):
            missing = sorted(required - set(item if isinstance(item, dict) else {}))
            raise CommandError(f"{position}번째 문항의 필수 필드가 없습니다: {missing}")

        options = item["options"]
        if not isinstance(options, list) or len(options) != 4:
            raise CommandError(f"#{item['id']} 문항의 선택지는 정확히 4개여야 합니다.")

        correct_orders = [
            index
            for index, option in enumerate(options, start=1)
            if option.get("is_correct") is True
        ]
        if len(correct_orders) != 1:
            raise CommandError(f"#{item['id']} 문항에는 정답 선택지가 정확히 1개여야 합니다.")
        if item["answer"] != correct_orders[0]:
            raise CommandError(f"#{item['id']} 문항의 answer와 is_correct가 일치하지 않습니다.")

        vulnerability = item["vulnerability_analysis"]
        if not isinstance(vulnerability, dict) or not {
            "weakness",
            "feedback",
        }.issubset(vulnerability):
            raise CommandError(f"#{item['id']} 문항의 취약점 분석 데이터가 올바르지 않습니다.")
