from django.conf import settings
from django.db import models


class Asset(models.Model):
    class Category(models.TextChoices):
        HOLD_INVEST = 'HOLD_INVEST', '보유·투자'
        INSURANCE_PENSION = 'INSURANCE_PENSION', '보험·연금'
        REAL_ESTATE_ETC = 'REAL_ESTATE_ETC', '부동산 및 기타'

    class AssetType(models.TextChoices):
        DEPOSIT = 'DEPOSIT', '예금'
        SAVINGS = 'SAVINGS', '적금'
        FOREIGN_CURRENCY = 'FOREIGN_CURRENCY', '외화예금'
        STOCK = 'STOCK', '주식'
        ETF = 'ETF', 'ETF'
        FUND = 'FUND', '펀드'
        CRYPTO = 'CRYPTO', '가상자산'
        INSURANCE = 'INSURANCE', '보험'
        PENSION = 'PENSION', '연금'
        REAL_ESTATE = 'REAL_ESTATE', '부동산'
        VEHICLE = 'VEHICLE', '자동차'
        OTHER = 'OTHER', '기타'

    # 대시보드 비중 차트에서 개별 종목으로 따로 표시할 유형 (묶어서 합산하지 않음)
    ITEMIZED_TYPES = {AssetType.STOCK, AssetType.ETF, AssetType.FUND, AssetType.CRYPTO}

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='assets')
    category = models.CharField(max_length=32, choices=Category.choices)
    # 캡쳐 화면의 소제목 (예: 은행, 증권, 보험사, 연금, 부동산)
    group = models.CharField(max_length=50, blank=True, default='')
    # 세부 유형 (예금/적금/외화예금/주식/ETF 등) — 대시보드 비중 차트의 분류 단위
    asset_type = models.CharField(max_length=32, choices=AssetType.choices, default=AssetType.OTHER)
    # 기관명 (예: 신한, KB국민, LG전자) — 표시용. 로고만 있고 텍스트가 없는 항목은
    # OCR마다 추출값이 들쑥날쑥해 업서트 키에서는 제외한다 (item_name이 보통 기관명을 포함함).
    institution = models.CharField(max_length=100, blank=True, default='')
    # 항목명 (예: "신한 주거래 우대통장(저축예금)") — 업서트 키
    item_name = models.CharField(max_length=200)
    amount = models.BigIntegerField()
    # 주식/ETF/펀드/가상자산일 때만 사용 (보유 수량, 1주당 현재가). 화면에 안 보이면 비워둠.
    # decimal_places=8: 가상자산은 0.00012345개처럼 소수점이 길게 나오는 경우가 있어 여유있게 잡음.
    quantity = models.DecimalField(max_digits=24, decimal_places=8, null=True, blank=True)
    current_price = models.DecimalField(max_digits=18, decimal_places=2, null=True, blank=True)
    # 모든 자산 공통 — 사용자가 직접 작성하는 메모. OCR 재업로드 시 건드리지 않음.
    memo = models.TextField(blank=True, default='')
    snapshot_date = models.DateField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'category', 'item_name')
        ordering = ['category', 'group', 'institution', 'item_name']

    def __str__(self):
        return f'{self.user_id} / {self.category} / {self.item_name} / {self.amount}'

    @property
    def breakdown_label(self):
        """대시보드 비중 차트에 쓰는 표시 이름. 주식/ETF/펀드/가상자산은 종목명 그대로, 그 외는 유형명으로 묶는다."""
        if self.asset_type in self.ITEMIZED_TYPES:
            return self.item_name
        return self.get_asset_type_display()


class AssetSnapshotLog(models.Model):
    """캡쳐 이미지를 업로드해 OCR 확정(저장)할 때마다 한 건씩 기록 — 대시보드 추이용."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='asset_snapshot_logs')
    captured_at = models.DateTimeField(auto_now_add=True)
    total_amount = models.BigIntegerField(default=0)
    category_totals = models.JSONField(default=dict)
    source_image = models.ImageField(upload_to='asset_uploads/', null=True, blank=True)
    raw_ocr_json = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ['-captured_at']

    def __str__(self):
        return f'{self.user_id} snapshot @ {self.captured_at:%Y-%m-%d %H:%M}'
