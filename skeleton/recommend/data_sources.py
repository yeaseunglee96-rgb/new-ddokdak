"""처방전 생성을 위한 사용자 데이터 수집.

모든 함수는 ``user`` 객체(=``request.user``)만 받고 항상 ``filter(user=user)``로 조회한다.
user_id를 파라미터로 받지 않는 것은 의도적인 설계다 — 다른 사용자의 데이터를 조회할 수 있는
경로 자체를 코드에서 없앤다.
"""
from collections import Counter

from assets.models import Asset
from finlife.models import DepositSubscription, SavingSubscription
from quiz.models import QuizAttempt


def collect_holdings(user):
    """보유 자산 요약 — 유형별 합계 + 종목 단위(주식/ETF/펀드/가상자산) 비중."""
    assets = Asset.objects.filter(user=user)
    total = sum(a.amount for a in assets) or 1

    by_type = Counter()
    items = []
    for asset in assets:
        by_type[asset.get_asset_type_display()] += asset.amount
        if asset.asset_type in Asset.ITEMIZED_TYPES:
            items.append({
                'item_name': asset.item_name,
                'asset_type': asset.asset_type,
                'amount': asset.amount,
                'weight': round(asset.amount / total, 4),
            })

    return {
        'total_amount': total if assets.exists() else 0,
        'by_type': dict(by_type),
        'items': sorted(items, key=lambda x: -x['amount']),
    }


def collect_savings(user):
    """예적금 가입 내역."""
    deposits = DepositSubscription.objects.filter(user=user).select_related('option__product')
    savings = SavingSubscription.objects.filter(user=user).select_related('option__product')

    return {
        'deposits': [
            {
                'product_name': sub.option.product.fin_prdt_nm,
                'bank': sub.option.product.kor_co_nm,
                'term_months': sub.option.save_trm,
                'rate': sub.option.intr_rate2,
            }
            for sub in deposits
        ],
        'savings': [
            {
                'product_name': sub.option.product.fin_prdt_nm,
                'bank': sub.option.product.kor_co_nm,
                'term_months': sub.option.save_trm,
                'rate': sub.option.intr_rate2,
            }
            for sub in savings
        ],
    }


def collect_quiz_profile(user):
    """퀴즈 풀이 내역 기반 약점/강점 개념 집계 (weakness 필드 단위)."""
    attempts = QuizAttempt.objects.filter(user=user).select_related('question')

    per_concept = Counter()
    correct_per_concept = Counter()
    for attempt in attempts:
        weakness = attempt.question.weakness
        per_concept[weakness] += 1
        if attempt.is_correct:
            correct_per_concept[weakness] += 1

    concept_accuracy = {
        concept: round(correct_per_concept[concept] / count, 2)
        for concept, count in per_concept.items()
    }
    weak_concepts = sorted(concept_accuracy, key=concept_accuracy.get)[:5]
    strong_concepts = sorted(concept_accuracy, key=concept_accuracy.get, reverse=True)[:5]

    total_attempts = sum(per_concept.values())
    overall_accuracy = round(sum(correct_per_concept.values()) / total_attempts, 2) if total_attempts else None

    return {
        'total_attempts': total_attempts,
        'overall_accuracy': overall_accuracy,
        'concept_accuracy': concept_accuracy,
        'weak_concepts': weak_concepts,
        'strong_concepts': strong_concepts,
    }


def collect_tier(user):
    return {
        'level': user.level,
        'points': user.points,
        'knowledge_score': user.knowledge_score,
    }


def collect_user_financial_profile(user):
    return {
        'holdings': collect_holdings(user),
        'savings': collect_savings(user),
        'quiz_profile': collect_quiz_profile(user),
        'tier': collect_tier(user),
    }
