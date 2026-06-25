from django.conf import settings
from django.db import models


class DepositProducts(models.Model):
    """정기예금 상품 마스터 (finlife_depositproducts).

    fin_prdt_cd 가 외부 API의 중복판별 키이며 UNIQUE 제약으로
    F1303-1④ '중복 없이 신규 데이터만 저장'을 DB 레벨에서 보장한다.
    """
    fin_prdt_cd = models.CharField(max_length=100, unique=True)  # 금융 상품 코드 (중복판별 키)
    kor_co_nm = models.CharField(max_length=100)                 # 금융 회사 명
    fin_prdt_nm = models.CharField(max_length=100)               # 금융 상품 명
    etc_note = models.TextField()                                # 금융 상품 설명
    join_deny = models.IntegerField()                            # 가입 제한
    join_member = models.TextField()                             # 가입 대상
    join_way = models.TextField()                                # 가입 방법
    spcl_cnd = models.TextField()                                # 우대 조건

    def __str__(self):
        return f'[{self.fin_prdt_cd}] {self.kor_co_nm} - {self.fin_prdt_nm}'


class DepositOptions(models.Model):
    """정기예금 기간별 금리 옵션 (finlife_depositoptions).

    하나의 상품에 저축 기간(6/12/24/36개월)마다 한 행이 존재한다.
    (product, intr_rate_type_nm, save_trm) 조합이 옵션의 자연 키이며,
    UniqueConstraint로 동일 기간·금리 유형 옵션의 중복 저장을 막는다.
    """
    product = models.ForeignKey(
        DepositProducts, on_delete=models.CASCADE, related_name='options'
    )
    fin_prdt_cd = models.CharField(max_length=100)        # 부모 상품 코드(비정규화 복사본)
    intr_rate_type_nm = models.CharField(max_length=100)  # 저축 금리 유형명 (단리/복리)
    intr_rate = models.FloatField(default=-1)             # 저축 금리 (-1 = API 미제공 센티널)
    intr_rate2 = models.FloatField(default=-1)            # 최고 우대 금리
    save_trm = models.IntegerField()                      # 저축 기간(개월)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['product', 'intr_rate_type_nm', 'save_trm'],
                name='uniq_deposit_option',
            )
        ]

    def __str__(self):
        return f'{self.fin_prdt_cd} / {self.save_trm}개월 / {self.intr_rate2}%'


class SavingProducts(models.Model):
    """적금 상품 마스터 (finlife_savingproducts).

    컬럼 구조는 DepositProducts 와 동일하나 외부 API가 별개 엔드포인트로
    제공하고 옵션 필드(rsrv_type_nm)가 달라 별도 테이블로 분리한다.
    """
    fin_prdt_cd = models.CharField(max_length=100, unique=True)
    kor_co_nm = models.CharField(max_length=100)
    fin_prdt_nm = models.CharField(max_length=100)
    etc_note = models.TextField()
    join_deny = models.IntegerField()
    join_member = models.TextField()
    join_way = models.TextField()
    spcl_cnd = models.TextField()

    def __str__(self):
        return f'[{self.fin_prdt_cd}] {self.kor_co_nm} - {self.fin_prdt_nm}'


class SavingOptions(models.Model):
    """적금 기간별 금리 옵션 (finlife_savingoptions).

    DepositOptions 구조 + 적금 전용 필드 rsrv_type_nm(적립 유형) 추가.
    upsert 키는 (product, intr_rate_type_nm, rsrv_type_nm, save_trm).
    """
    product = models.ForeignKey(
        SavingProducts, on_delete=models.CASCADE, related_name='options'
    )
    fin_prdt_cd = models.CharField(max_length=100)
    intr_rate_type_nm = models.CharField(max_length=100)  # 저축 금리 유형명
    rsrv_type_nm = models.CharField(max_length=100)       # 적립 유형명 (정액적립식/자유적립식) — 적금 전용
    intr_rate = models.FloatField(default=-1, null=True, blank=True)
    intr_rate2 = models.FloatField(default=-1, null=True, blank=True)
    save_trm = models.IntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['product', 'intr_rate_type_nm', 'rsrv_type_nm', 'save_trm'],
                name='uniq_saving_option',
            )
        ]

    def __str__(self):
        return f'{self.fin_prdt_cd} / {self.rsrv_type_nm} / {self.save_trm}개월'


class DepositSubscription(models.Model):
    """정기예금 가입(구독) — 회원 ↔ '특정 기간·금리 옵션' 관계의 영속화.

    상품 마스터가 아니라 옵션(DepositOptions)에 FK 를 건다. 사용자가 정확히
    몇 개월 만기·몇 % 금리로 가입했는지 트래킹해 금리 그래프/맞춤 진단에 쓴다.
    UniqueConstraint(user, option) 로 동일 옵션 중복 가입을 DB 레벨에서 막는다.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='deposit_subscriptions',
    )
    option = models.ForeignKey(
        DepositOptions, on_delete=models.CASCADE, related_name='subscriptions',
    )
    joined_at = models.DateTimeField(auto_now_add=True)  # '가입하기' 클릭 시각

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'option'], name='uniq_deposit_subscription'
            )
        ]
        ordering = ['-joined_at']

    def __str__(self):
        return f'{self.user} → {self.option}'


class SavingSubscription(models.Model):
    """적금 가입(구독) — DepositSubscription 과 동일 패턴, 적금 옵션에 한정."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='saving_subscriptions',
    )
    option = models.ForeignKey(
        SavingOptions, on_delete=models.CASCADE, related_name='subscriptions',
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'option'], name='uniq_saving_subscription'
            )
        ]
        ordering = ['-joined_at']

    def __str__(self):
        return f'{self.user} → {self.option}'
