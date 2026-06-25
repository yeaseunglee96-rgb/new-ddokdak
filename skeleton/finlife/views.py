import requests
from django.db.models import Max
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status, generics, filters
from .models import (
    DepositProducts, DepositOptions, SavingProducts, SavingOptions,
    DepositSubscription, SavingSubscription,
)
from .serializers import (
    DepositProductsSerializer, DepositOptionsSerializer,
    SavingProductsSerializer, SavingOptionsSerializer,
    DepositProductSerializer, SavingProductSerializer,
    DepositSubscriptionSerializer, SavingSubscriptionSerializer,
)
from .services import update_deposit_products, update_saving_products, FinlifeAPIError

@api_view(['POST'])
@permission_classes([AllowAny])
def save_deposit_products(request):
    """[F1303-1] 금융감독원 API의 신규 정기예금 상품/옵션을 저장한다.

    실제 적재 로직은 services.update_deposit_products 가 담당하며,
    트랜잭션과 신규 데이터 중복 판별(get_or_create)은 서비스에서 처리한다.
    """
    try:
        stats = update_deposit_products()
    except FinlifeAPIError as e:
        return Response({"error": str(e)}, status=status.HTTP_502_BAD_GATEWAY)
    except requests.RequestException as e:
        return Response({"error": f"네트워크 오류: {e}"}, status=status.HTTP_502_BAD_GATEWAY)
    except Exception as e:
        return Response({"error": f"적재 실패: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response({"message": "정기예금 데이터 갱신 완료", **stats})

@api_view(['POST'])
@permission_classes([AllowAny])
def save_saving_products(request):
    """[F1303-1] 금융감독원 API의 신규 적금 상품/옵션을 저장한다."""
    try:
        stats = update_saving_products()
    except FinlifeAPIError as e:
        return Response({"error": str(e)}, status=status.HTTP_502_BAD_GATEWAY)
    except requests.RequestException as e:
        return Response({"error": f"네트워크 오류: {e}"}, status=status.HTTP_502_BAD_GATEWAY)
    except Exception as e:
        return Response({"error": f"적재 실패: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response({"message": "적금 데이터 갱신 완료", **stats})

@api_view(['GET'])
def deposit_products(request):
    """전체 정기예금 목록 반환 (단순 조회)"""
    products = DepositProducts.objects.all()
    serializer = DepositProductsSerializer(products, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def saving_products(request):
    """전체 적금 목록 반환"""
    products = SavingProducts.objects.all()
    serializer = SavingProductsSerializer(products, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def deposit_product_options(request, fin_prdt_cd):
    """특정 상품의 옵션 리스트 조회"""
    try:
        product = DepositProducts.objects.get(fin_prdt_cd=fin_prdt_cd)
    except DepositProducts.DoesNotExist:
        return Response({"error": "상품을 찾을 수 없습니다."}, status=status.HTTP_404_NOT_FOUND)
    options = product.options.all()
    serializer = DepositOptionsSerializer(options, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def top_rate(request):
    """최고 금리 예금 상품 및 옵션 조회"""
    top_option = (
        DepositOptions.objects.filter(intr_rate2__gte=0)
        .order_by('-intr_rate2')
        .select_related('product')
        .first()
    )
    if top_option:
        serializer = DepositProductSerializer(top_option.product)
        return Response(serializer.data)
    return Response({"error": "No data found"}, status=404)

@api_view(['GET'])
def top_saving_rate(request):
    """최고 금리 적금 상품 및 옵션 조회"""
    top_option = (
        SavingOptions.objects.filter(intr_rate2__gte=0)
        .order_by('-intr_rate2')
        .select_related('product')
        .first()
    )
    if top_option:
        serializer = SavingProductSerializer(top_option.product)
        return Response(serializer.data)
    return Response({"error": "No data found"}, status=404)


# ===========================================================================
# F1303-2 예적금 목록 조회 (필터 / 검색 / 정렬 + 상세 라우팅)
# ===========================================================================
class _ProductFilterMixin:
    """은행(kor_co_nm) 필터 + 기간(save_trm) 필터 + 옵션 prefetch + 정렬용 어노테이션.

    DRF 내장 SearchFilter / OrderingFilter 와 결합해 백엔드 레벨에서
    안전하게 검색·정렬을 처리한다. (django-filter 미설치 환경 대응)
    """
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # ?search= → 상품명 / 금융회사명 부분일치 검색
    search_fields = ['fin_prdt_nm', 'kor_co_nm']
    # ?ordering=-max_intr_rate2 (최고 우대 금리순) / max_save_trm (기간순) / fin_prdt_nm
    ordering_fields = ['max_intr_rate2', 'max_intr_rate', 'max_save_trm', 'fin_prdt_nm']
    ordering = ['-max_intr_rate2']  # 기본: 최고 우대 금리 높은 순

    model = None  # 하위 클래스에서 지정

    def get_queryset(self):
        qs = self.model.objects.prefetch_related('options').annotate(
            max_intr_rate2=Max('options__intr_rate2'),
            max_intr_rate=Max('options__intr_rate'),
            max_save_trm=Max('options__save_trm'),
        )
        params = self.request.query_params

        # ② 금융회사명(은행)별 필터
        kor_co_nm = params.get('kor_co_nm')
        if kor_co_nm:
            qs = qs.filter(kor_co_nm__icontains=kor_co_nm)

        # 저축 기간(개월) 필터 — 해당 기간 옵션을 가진 상품만
        save_trm = params.get('save_trm')
        if save_trm:
            qs = qs.filter(options__save_trm=save_trm).distinct()

        return qs


class DepositProductListView(_ProductFilterMixin, generics.ListAPIView):
    """정기예금 목록 조회.

    GET /finlife/api/products/deposit/
        ?kor_co_nm=국민      (은행 필터)
        &search=정기         (상품명/회사명 검색)
        &ordering=-max_intr_rate2  (최고 우대 금리순)
        &save_trm=12         (12개월 옵션 보유 상품)
    """
    model = DepositProducts
    serializer_class = DepositProductSerializer


class SavingProductListView(_ProductFilterMixin, generics.ListAPIView):
    """적금 목록 조회. 파라미터 규격은 정기예금과 동일."""
    model = SavingProducts
    serializer_class = SavingProductSerializer


class DepositProductDetailView(generics.RetrieveAPIView):
    """정기예금 상세 — 카드 클릭 시 fin_prdt_cd 로 진입.

    GET /finlife/api/products/deposit/<fin_prdt_cd>/
    """
    queryset = DepositProducts.objects.prefetch_related('options').all()
    serializer_class = DepositProductSerializer
    lookup_field = 'fin_prdt_cd'


class SavingProductDetailView(generics.RetrieveAPIView):
    """적금 상세 — GET /finlife/api/products/saving/<fin_prdt_cd>/"""
    queryset = SavingProducts.objects.prefetch_related('options').all()
    serializer_class = SavingProductSerializer
    lookup_field = 'fin_prdt_cd'


# ===========================================================================
# F1303-3 가입(구독) 처리 — 로그인 사용자 전용
#   GET  : 내 가입 목록 조회 (F1308 가입 상품 리스트에도 재사용)
#   POST : 옵션 ID 기준 가입 (동일 옵션 중복 가입 방지)
#   DELETE(상세 뷰): 가입 취소
# ===========================================================================
class DepositSubscriptionListCreateView(generics.ListCreateAPIView):
    """정기예금 가입 목록 조회 / 가입 처리.

    GET  /finlife/api/subscriptions/deposit/        → 내 가입 목록
    POST /finlife/api/subscriptions/deposit/        → body: {"option": <option_id>}
    """
    serializer_class = DepositSubscriptionSerializer
    permission_classes = [IsAuthenticated]  # 로그인 사용자만 (③)

    def get_queryset(self):
        return (
            DepositSubscription.objects
            .filter(user=self.request.user)
            .select_related('option', 'option__product')
        )

    def perform_create(self, serializer):
        # ④ user 는 클라이언트 입력이 아니라 인증 주체에서 주입
        serializer.save(user=self.request.user)


class DepositSubscriptionDeleteView(generics.DestroyAPIView):
    """정기예금 가입 취소 — DELETE /finlife/api/subscriptions/deposit/<pk>/

    본인 소유 구독만 삭제 가능(queryset 을 user 로 한정)."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DepositSubscription.objects.filter(user=self.request.user)


class SavingSubscriptionListCreateView(generics.ListCreateAPIView):
    """적금 가입 목록 조회 / 가입 처리. 규격은 정기예금과 동일."""
    serializer_class = SavingSubscriptionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            SavingSubscription.objects
            .filter(user=self.request.user)
            .select_related('option', 'option__product')
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class SavingSubscriptionDeleteView(generics.DestroyAPIView):
    """적금 가입 취소 — DELETE /finlife/api/subscriptions/saving/<pk>/"""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SavingSubscription.objects.filter(user=self.request.user)
