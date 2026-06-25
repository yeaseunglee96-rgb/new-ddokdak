from django.db import models
from django.conf import settings


class TickerSymbolCache(models.Model):
    """종목명 → 티커 심볼 해석 결과 캐시.

    종목명-티커 매핑은 사용자와 무관해 전역으로 공유한다. 마스터 파일/Yahoo 검색으로 1회
    해석한 뒤 저장해두고, 이후 모든 처방전 생성 요청은 LLM/외부 호출 없이 이 테이블만 조회한다.
    """
    item_name = models.CharField(max_length=200, unique=True)
    ticker = models.CharField(max_length=20, blank=True, default='')
    market = models.CharField(max_length=20, blank=True, default='')  # 'KR' | 'US' | '' (해석 실패)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.item_name} -> {self.ticker or "?"}'


class Prescription(models.Model):
    """한 번의 '처방전 발행' 결과. 처방전 탭 + 시황분석 탭 내용을 함께 저장해 기록 조회에 쓴다."""

    class CostType(models.TextChoices):
        FREE = 'free', '무료'
        TOKEN = 'token', '토큰'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='prescriptions',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    tier_at_creation = models.PositiveSmallIntegerField()
    cost_type = models.CharField(max_length=10, choices=CostType.choices)
    recommendation_content = models.JSONField(default=dict)
    market_report_content = models.JSONField(default=dict)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user_id} 처방전 @ {self.created_at:%Y-%m-%d %H:%M}'


class TokenChargeRequest(models.Model):
    """계좌이체 안내 후 사용자가 등록하는 토큰 충전 신청. 관리자가 입금 확인 후 admin에서 승인한다."""

    class Status(models.TextChoices):
        PENDING = 'pending', '대기중'
        APPROVED = 'approved', '승인됨'
        REJECTED = 'rejected', '거절됨'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='token_charge_requests',
    )
    requested_tokens = models.PositiveIntegerField()
    amount_won = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user_id} {self.requested_tokens}토큰 ({self.get_status_display()})'
