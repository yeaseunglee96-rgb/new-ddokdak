import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from neuromap.models import Concept, ConceptRelationship, QuizOption, QuizQuestion
from neuromap.taxonomy import CONCEPTS, RELATIONSHIPS, classify_weakness

DEFAULT_QUIZ_FILE = settings.BASE_DIR.parent / "DB" / "ddokdi_quiz_corrected_1_600.json"


class Command(BaseCommand):
    help = (
        "매크로 개념(Concept) 53개 + 관계(ConceptRelationship)를 시드하고, "
        "600문항 퀴즈 JSON을 QuizQuestion/QuizOption으로 적재하며 각 문항을 "
        "세부 weakness 대신 매크로 개념에 연결한다."
    )

    def add_arguments(self, parser):
        parser.add_argument("--file", default=str(DEFAULT_QUIZ_FILE))

    @transaction.atomic
    def handle(self, *args, **options):
        self._seed_concepts()
        self._seed_relationships()
        self._load_questions(Path(options["file"]).resolve())

    def _seed_concepts(self):
        created = 0
        for key, (name, domain, description) in CONCEPTS.items():
            _, was_created = Concept.objects.update_or_create(
                key=key, defaults={"name": name, "domain": domain, "description": description}
            )
            created += int(was_created)
        self.stdout.write(self.style.SUCCESS(f"개념(Concept) 적재: 신규 {created}개, 전체 {Concept.objects.count()}개"))

    def _seed_relationships(self):
        concepts = {c.key: c for c in Concept.objects.all()}
        created = 0
        for from_key, to_key, relation_type in RELATIONSHIPS:
            _, was_created = ConceptRelationship.objects.update_or_create(
                from_concept=concepts[from_key],
                to_concept=concepts[to_key],
                defaults={"relation_type": relation_type},
            )
            created += int(was_created)
        self.stdout.write(
            self.style.SUCCESS(f"관계(ConceptRelationship) 적재: 신규 {created}개, 전체 {ConceptRelationship.objects.count()}개")
        )

    def _load_questions(self, path: Path):
        if not path.is_file():
            raise CommandError(f"퀴즈 JSON 파일을 찾을 수 없습니다: {path}")

        with path.open(encoding="utf-8-sig") as f:
            questions = json.load(f)

        concepts = {c.key: c for c in Concept.objects.all()}
        created, skipped, unmatched = 0, 0, []

        for item in questions:
            number = item["id"]
            if QuizQuestion.objects.filter(number=number).exists():
                skipped += 1
                continue

            vulnerability = item["vulnerability_analysis"]
            weakness = vulnerability["weakness"]
            concept_key = classify_weakness(weakness)
            if concept_key is None:
                unmatched.append((number, weakness))
                concept = None
            else:
                concept = concepts[concept_key]

            question = QuizQuestion.objects.create(
                number=number,
                category=item["category"],
                type=item["type"],
                level=item["level"],
                question=item["question"],
                answer_index=item["answer"],
                explanation=item["explanation"],
                weakness=weakness,
                feedback=vulnerability["feedback"],
                concept=concept,
            )
            QuizOption.objects.bulk_create(
                [
                    QuizOption(question=question, order=i, content=opt["content"], is_correct=opt["is_correct"])
                    for i, opt in enumerate(item["options"], start=1)
                ]
            )
            created += 1

        self.stdout.write(
            self.style.SUCCESS(f"퀴즈 적재: 신규 {created}문항, 중복 제외 {skipped}문항, 전체 {QuizQuestion.objects.count()}문항")
        )
        if unmatched:
            self.stdout.write(self.style.WARNING(f"분류 실패 {len(unmatched)}건: {unmatched[:5]}"))
