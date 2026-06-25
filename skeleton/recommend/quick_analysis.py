"""'지식수준 기반 빠른 진단' — AI(LLM) 호출 없이 레벨/지식점수/자산 비중만으로 즉시 계산.

community/llm.py의 get_recommendations()(Upstage 호출)를 더 이상 쓰지 않고, 이 모듈로
대체한다. 응답 스키마(status/summary/strategy/recommended_assets/learning_tip)는
프론트(RecommendationView.vue)와의 호환을 위해 기존과 동일하게 유지한다.
"""
from collections import Counter

from . import data_sources

_DETAILED_ASSETS = ['ETF', '배당주', '국채']
_DIVERSIFY_ASSETS = ['ETF', '예적금', '국채']
_SAFE_ASSETS = ['예적금', '적금', 'CMA']
_CONCENTRATION_THRESHOLD = 0.5  # 단일 자산유형이 전체의 50% 이상이면 편중으로 간주

# assets.Asset.AssetType의 표시 라벨(get_asset_type_display()) -> 학습 사이트 분류(quiz.CATEGORY_CHOICES와 동일 6분류)
_LEARNING_CATEGORY_MAP = {
    '예금': '예금/적금', '적금': '예금/적금', '외화예금': '예금/적금',
    '주식': '증권', 'ETF': '증권', '펀드': '증권', '가상자산': '증권',
    '보험': '보험', '연금': '보험',
    '부동산': '부동산',
    '자동차': '일반', '기타': '일반',
}
_ALL_LEARNING_CATEGORIES = ['일반', '증권', '채권', '예금/적금', '보험', '부동산']


def _ordered_learning_categories(by_type):
    """보유 비중이 큰 분류부터, 보유가 없는 분류는 기본 순서로 뒤에 채워 항상 6개 모두 반환."""
    weights = Counter()
    for label, amount in by_type.items():
        category = _LEARNING_CATEGORY_MAP.get(label, '일반')
        weights[category] += amount

    ordered = [category for category, _ in weights.most_common()]
    for category in _ALL_LEARNING_CATEGORIES:
        if category not in ordered:
            ordered.append(category)
    return ordered


def generate_quick_recommendation(user):
    holdings = data_sources.collect_holdings(user)
    tier = data_sources.collect_tier(user)
    quiz_profile = data_sources.collect_quiz_profile(user)

    score = round((tier['knowledge_score'] or 0) * 100)
    status = '충분' if score >= 70 else '부족'

    by_type = holdings['by_type']
    total = holdings['total_amount'] or 0
    top_type, top_amount = max(by_type.items(), key=lambda kv: kv[1]) if by_type else (None, 0)
    top_weight = round(top_amount / total, 2) if total else 0
    is_concentrated = total > 0 and top_weight >= _CONCENTRATION_THRESHOLD

    if score >= 70:
        strategy = f"지식 점수가 {score}점으로 충분해요. 적극적인 자산 다각화를 시도해볼 단계입니다."
        recommended_assets = _DIVERSIFY_ASSETS if is_concentrated else _DETAILED_ASSETS
    else:
        strategy = f"지식 점수가 {score}점으로 아직 기초를 다지는 단계예요. 원금 보존과 기초 학습에 집중하는 게 안전합니다."
        recommended_assets = _SAFE_ASSETS

    if is_concentrated and top_type:
        strategy += f" 다만 보유 자산의 {round(top_weight * 100)}%가 '{top_type}'에 몰려 있어 분산 투자가 필요해요."

    summary = f"Lv.{tier['level']} · 지식점수 {score}점 기준 분석입니다."
    if top_type:
        summary += f" 보유자산 중 '{top_type}' 비중이 가장 큽니다({round(top_weight * 100)}%)."

    weak_concepts = quiz_profile['weak_concepts']
    if weak_concepts:
        learning_tip = f"'{weak_concepts[0]}' 개념의 정답률이 낮아요. 이 부분을 먼저 학습해보세요."
    else:
        learning_tip = '퀴즈를 더 풀어보면 약점 개념을 분석해 학습 팁을 드릴 수 있어요.'

    overall_accuracy = quiz_profile['overall_accuracy']
    quiz_accuracy_pct = round(overall_accuracy * 100) if overall_accuracy is not None else None
    diversification_pct = round((1 - top_weight) * 100) if total else None

    return {
        'status': status,
        'summary': summary,
        'strategy': strategy,
        'recommended_assets': recommended_assets,
        'learning_tip': learning_tip,
        'learning_categories': _ordered_learning_categories(by_type),
        'knowledge_score_pct': score,
        'quiz_accuracy_pct': quiz_accuracy_pct,
        'diversification_pct': diversification_pct,
    }
