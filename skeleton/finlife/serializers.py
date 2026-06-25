from rest_framework import serializers
from .models import (
    DepositProducts, DepositOptions, SavingProducts, SavingOptions,
    DepositSubscription, SavingSubscription,
)

class DepositOptionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = DepositOptions
        fields = '__all__'
        read_only_fields = ('product',)

class DepositProductsSerializer(serializers.ModelSerializer):
    options = DepositOptionsSerializer(many=True, read_only=True)

    class Meta:
        model = DepositProducts
        fields = '__all__'

class SavingOptionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavingOptions
        fields = '__all__'
        read_only_fields = ('product',)

class SavingProductsSerializer(serializers.ModelSerializer):
    options = SavingOptionsSerializer(many=True, read_only=True)

    class Meta:
        model = SavingProducts
        fields = '__all__'


# ---------------------------------------------------------------------------
# F1303-2 예적금 목록 조회 — 카드 UI 최적화 Serializer
#
# 상품 마스터 + 기간별 금리 옵션(역참조 nested) 를 한 번에 내려주고,
# 목록 카드에서 바로 쓸 수 있도록 최고 우대 금리/최장 저축 기간 요약값을
# 함께 제공한다. (options 는 view 에서 prefetch_related 로 미리 로드)
# ---------------------------------------------------------------------------
class DepositProductSerializer(serializers.ModelSerializer):
    options = DepositOptionsSerializer(many=True, read_only=True)  # 역방향 nested
    max_intr_rate2 = serializers.SerializerMethodField()  # 카드에 표시할 최고 우대 금리
    max_intr_rate = serializers.SerializerMethodField()   # 카드에 표시할 최고 기본 금리
    max_save_trm = serializers.SerializerMethodField()    # 최장 저축 기간(개월)

    class Meta:
        model = DepositProducts
        fields = [
            'id', 'fin_prdt_cd', 'kor_co_nm', 'fin_prdt_nm',
            'etc_note', 'join_deny', 'join_member', 'join_way', 'spcl_cnd',
            'max_intr_rate', 'max_intr_rate2', 'max_save_trm', 'options',
        ]

    def get_max_intr_rate2(self, obj):
        rates = [o.intr_rate2 for o in obj.options.all() if o.intr_rate2 not in (None, -1)]
        return max(rates) if rates else None

    def get_max_intr_rate(self, obj):
        rates = [o.intr_rate for o in obj.options.all() if o.intr_rate not in (None, -1)]
        return max(rates) if rates else None

    def get_max_save_trm(self, obj):
        trms = [o.save_trm for o in obj.options.all() if o.save_trm is not None]
        return max(trms) if trms else None


class SavingProductSerializer(serializers.ModelSerializer):
    options = SavingOptionsSerializer(many=True, read_only=True)  # 역방향 nested (rsrv_type_nm 포함)
    max_intr_rate2 = serializers.SerializerMethodField()
    max_intr_rate = serializers.SerializerMethodField()
    max_save_trm = serializers.SerializerMethodField()

    class Meta:
        model = SavingProducts
        fields = [
            'id', 'fin_prdt_cd', 'kor_co_nm', 'fin_prdt_nm',
            'etc_note', 'join_deny', 'join_member', 'join_way', 'spcl_cnd',
            'max_intr_rate', 'max_intr_rate2', 'max_save_trm', 'options',
        ]

    def get_max_intr_rate2(self, obj):
        rates = [o.intr_rate2 for o in obj.options.all() if o.intr_rate2 not in (None, -1)]
        return max(rates) if rates else None

    def get_max_intr_rate(self, obj):
        rates = [o.intr_rate for o in obj.options.all() if o.intr_rate not in (None, -1)]
        return max(rates) if rates else None

    def get_max_save_trm(self, obj):
        trms = [o.save_trm for o in obj.options.all() if o.save_trm is not None]
        return max(trms) if trms else None


# ---------------------------------------------------------------------------
# F1303-3 가입(구독) 처리 Serializer
#
# 쓰기(POST): option(PK)만 받고 user 는 view 에서 request.user 로 주입.
# 읽기(GET): 가입 목록 카드/그래프에 바로 쓸 수 있도록 옵션·상품 정보를 역참조.
# validate() 에서 동일 유저-옵션 중복 가입을 밸리데이션 레벨에서 선제 차단.
# ---------------------------------------------------------------------------
class DepositSubscriptionSerializer(serializers.ModelSerializer):
    option = serializers.PrimaryKeyRelatedField(queryset=DepositOptions.objects.all())
    option_detail = DepositOptionsSerializer(source='option', read_only=True)
    fin_prdt_cd = serializers.CharField(source='option.product.fin_prdt_cd', read_only=True)
    fin_prdt_nm = serializers.CharField(source='option.product.fin_prdt_nm', read_only=True)
    kor_co_nm = serializers.CharField(source='option.product.kor_co_nm', read_only=True)

    class Meta:
        model = DepositSubscription
        fields = [
            'id', 'option', 'option_detail',
            'fin_prdt_cd', 'fin_prdt_nm', 'kor_co_nm', 'joined_at',
        ]
        read_only_fields = ['joined_at']

    def validate(self, attrs):
        user = self.context['request'].user
        if DepositSubscription.objects.filter(user=user, option=attrs['option']).exists():
            raise serializers.ValidationError({'option': '이미 가입한 옵션입니다.'})
        return attrs


class SavingSubscriptionSerializer(serializers.ModelSerializer):
    option = serializers.PrimaryKeyRelatedField(queryset=SavingOptions.objects.all())
    option_detail = SavingOptionsSerializer(source='option', read_only=True)
    fin_prdt_cd = serializers.CharField(source='option.product.fin_prdt_cd', read_only=True)
    fin_prdt_nm = serializers.CharField(source='option.product.fin_prdt_nm', read_only=True)
    kor_co_nm = serializers.CharField(source='option.product.kor_co_nm', read_only=True)

    class Meta:
        model = SavingSubscription
        fields = [
            'id', 'option', 'option_detail',
            'fin_prdt_cd', 'fin_prdt_nm', 'kor_co_nm', 'joined_at',
        ]
        read_only_fields = ['joined_at']

    def validate(self, attrs):
        user = self.context['request'].user
        if SavingSubscription.objects.filter(user=user, option=attrs['option']).exists():
            raise serializers.ValidationError({'option': '이미 가입한 옵션입니다.'})
        return attrs
