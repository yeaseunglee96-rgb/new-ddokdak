from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from . import llm as prescription_llm
from . import quick_analysis
from .models import Prescription, TokenChargeRequest


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_get_recommendations(request):
    """사용자의 지식 수준 및 자산 비중 기반 빠른 진단 API (AI 호출 없이 규칙 기반 계산)."""
    recommendation_data = quick_analysis.generate_quick_recommendation(request.user)
    return Response(recommendation_data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_token_status(request):
    """처방전 잔여 무료횟수/토큰, 결제 안내 정보."""
    user = request.user
    pending = TokenChargeRequest.objects.filter(user=user, status=TokenChargeRequest.Status.PENDING).exists()
    return Response({
        "free_prescriptions_remaining": user.free_prescriptions_remaining,
        "tokens": user.tokens,
        "has_pending_charge_request": pending,
        "prescription_token_cost": settings.PRESCRIPTION_TOKEN_COST,
        "token_price_per_unit_won": settings.TOKEN_PRICE_PER_UNIT_WON,
        "payment_bank_name": settings.PAYMENT_BANK_NAME,
        "payment_account_number": settings.PAYMENT_ACCOUNT_NUMBER,
        "payment_account_holder": settings.PAYMENT_ACCOUNT_HOLDER,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_prescription_generate(request):
    """처방전 발행 — 무료횟수 또는 토큰을 차감하고 처방전+시황분석을 함께 생성/저장한다.

    user는 항상 request.user 로만 한정한다(요청 바디로 다른 사용자를 조회할 수 있는 파라미터를
    받지 않는다).
    """
    user = request.user

    if user.free_prescriptions_remaining > 0:
        cost_type = Prescription.CostType.FREE
    elif user.tokens >= settings.PRESCRIPTION_TOKEN_COST:
        cost_type = Prescription.CostType.TOKEN
    else:
        return Response({"error": "payment_required"}, status=status.HTTP_402_PAYMENT_REQUIRED)

    recommendation_content = prescription_llm.generate_prescription(user)
    market_report_content = prescription_llm.generate_market_report(user)

    if cost_type == Prescription.CostType.FREE:
        user.free_prescriptions_remaining -= 1
        user.save(update_fields=['free_prescriptions_remaining'])
    else:
        user.tokens -= settings.PRESCRIPTION_TOKEN_COST
        user.save(update_fields=['tokens'])

    prescription = Prescription.objects.create(
        user=user,
        tier_at_creation=user.level,
        cost_type=cost_type,
        recommendation_content=recommendation_content,
        market_report_content=market_report_content,
    )

    return Response({
        "id": prescription.id,
        "created_at": prescription.created_at,
        "tier_at_creation": prescription.tier_at_creation,
        "cost_type": prescription.cost_type,
        "recommendation": prescription.recommendation_content,
        "market_report": prescription.market_report_content,
        "free_prescriptions_remaining": user.free_prescriptions_remaining,
        "tokens": user.tokens,
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_prescription_history(request):
    """처방전 발행 기록 — 반드시 request.user 소유 데이터만 반환한다."""
    prescriptions = Prescription.objects.filter(user=request.user)
    return Response([
        {
            "id": p.id,
            "created_at": p.created_at,
            "tier_at_creation": p.tier_at_creation,
            "cost_type": p.cost_type,
            "recommendation": p.recommendation_content,
            "market_report": p.market_report_content,
        }
        for p in prescriptions
    ])


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_token_charge_request(request):
    """토큰 충전 신청 — 계좌이체 안내 후 관리자 수동 승인을 기다리는 신청 건을 생성한다."""
    user = request.user
    try:
        requested_tokens = int(request.data.get('tokens', 0))
    except (TypeError, ValueError):
        requested_tokens = 0

    if requested_tokens <= 0:
        return Response({"error": "tokens는 1 이상이어야 합니다."}, status=status.HTTP_400_BAD_REQUEST)

    amount_won = requested_tokens * settings.TOKEN_PRICE_PER_UNIT_WON // settings.PRESCRIPTION_TOKEN_COST

    charge_request = TokenChargeRequest.objects.create(
        user=user, requested_tokens=requested_tokens, amount_won=amount_won,
    )

    return Response({
        "id": charge_request.id,
        "requested_tokens": charge_request.requested_tokens,
        "amount_won": charge_request.amount_won,
        "status": charge_request.status,
        "payment_bank_name": settings.PAYMENT_BANK_NAME,
        "payment_account_number": settings.PAYMENT_ACCOUNT_NUMBER,
        "payment_account_holder": settings.PAYMENT_ACCOUNT_HOLDER,
    }, status=status.HTTP_201_CREATED)
