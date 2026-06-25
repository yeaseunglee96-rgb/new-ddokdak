import random

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from neuromap.models import Concept, QuizAttempt, QuizQuestion, UserConceptKnowledge

User = get_user_model()

# concept_key -> 목표 숙련도(이 확률로 정답을 시뮬레이션). 여기 없는 개념은 미학습(잠김) 상태로 남는다.
DEMO_MASTERY_TARGETS = {
    # 기초는 잘 학습된 사용자 (마스터리 높음)
    "mac_basic_term": 0.9, "mac_gdp": 0.85, "mac_inflation": 0.8, "mac_monetary": 0.75,
    "dep_protection": 0.9, "dep_interest_calc": 0.85, "dep_product_basic": 0.7,
    "pension": 0.8, "mac_household": 0.7,
    # 증권은 보통 수준
    "stock_basics": 0.6, "valuation": 0.5, "etf_etn": 0.55, "market_mechanism": 0.45,
    "beh_bias": 0.6, "beh_return_calc": 0.5,
    # 채권/심화는 약함 (취약 영역으로 인사이트에 노출되어야 함)
    "bond_basics": 0.35, "duration_risk": 0.2, "yield_curve": 0.25, "credit_spread": 0.3,
    "market_theory_adv": 0.2, "derivatives": 0.15,
    # 보험/부동산은 일부만 손댄 상태
    "ins_basics": 0.55, "ins_product": 0.4,
    "re_loan_reg": 0.65, "re_tax": 0.4,
    "dep_tax": 0.45, "investor_protection": 0.3,
}


class Command(BaseCommand):
    help = "그래프/인사이트 시연용 데모 유저(demo/demo1234)와 가상 퀴즈 풀이 기록을 생성한다."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="demo")
        parser.add_argument("--password", default="demo1234")
        parser.add_argument("--attempts-per-concept", type=int, default=6)
        parser.add_argument("--seed", type=int, default=42)

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(options["seed"])
        user, created = User.objects.get_or_create(username=options["username"])
        if created:
            user.set_password(options["password"])
            user.save()

        QuizAttempt.objects.filter(user=user).delete()
        UserConceptKnowledge.objects.filter(user=user).delete()

        n_per = options["attempts_per_concept"]
        for key, target_mastery in DEMO_MASTERY_TARGETS.items():
            try:
                concept = Concept.objects.get(key=key)
            except Concept.DoesNotExist:
                continue

            questions = list(QuizQuestion.objects.filter(concept=concept)[:n_per])
            if not questions:
                continue

            knowledge, _ = UserConceptKnowledge.objects.get_or_create(user=user, concept=concept)
            for question in questions:
                is_correct = random.random() < target_mastery
                correct_option = question.options.filter(is_correct=True).first()
                wrong_option = question.options.filter(is_correct=False).first()
                selected = correct_option if is_correct else wrong_option
                QuizAttempt.objects.create(
                    user=user, question=question, selected_option=selected, is_correct=is_correct
                )
                knowledge.update_mastery(is_correct)

        self.stdout.write(
            self.style.SUCCESS(
                f"데모 유저 '{user.username}' (비밀번호: {options['password']}) 시드 완료. "
                f"학습된 개념 {UserConceptKnowledge.objects.filter(user=user).count()}개."
            )
        )
