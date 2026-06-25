import json

from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods, require_POST
from django.db.models import Count, Q
from .forms import CustomUserCreationForm, CustomUserChangeForm
from django.contrib import messages

# DRF imports
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from .serializers import UserSerializer, SignupSerializer
from .models import points_for_level, points_for_next_level


QUIZ_CATEGORY_LABELS = ['일반', '증권', '채권', '예금/적금', '보험', '부동산']


def _tier_from_score(score):
    if score >= 90:
        return 'diamond'
    if score >= 75:
        return 'platinum'
    if score >= 60:
        return 'gold'
    if score >= 40:
        return 'silver'
    return 'bronze'


def build_learning_tier_summary(user):
    from quiz.models import QuizAttempt

    rows = (
        QuizAttempt.objects
        .filter(user=user)
        .values('question__category')
        .annotate(total=Count('id'), correct=Count('id', filter=Q(is_correct=True)))
    )
    stats_by_category = {row['question__category']: row for row in rows}

    categories = []
    for category in QUIZ_CATEGORY_LABELS:
        row = stats_by_category.get(category, {'total': 0, 'correct': 0})
        total = row['total']
        correct = row['correct']
        score = round((correct / total) * 100) if total else 0
        categories.append({
            'category': category,
            'total': total,
            'correct': correct,
            'score': score,
            'tier': _tier_from_score(score),
        })

    overall_score = round((user.knowledge_score or 0) * 100)
    return {
        'overall_score': overall_score,
        'overall_tier': _tier_from_score(overall_score),
        'categories': categories,
    }


def _valid_rate(value):
    return value if value not in (None, -1) else None


def build_financial_product_summary(user):
    from finlife.models import DepositSubscription, SavingSubscription

    products = []

    deposit_subscriptions = (
        DepositSubscription.objects
        .filter(user=user)
        .select_related('option', 'option__product')
    )
    for subscription in deposit_subscriptions:
        option = subscription.option
        product = option.product
        products.append({
            'id': f'deposit-{subscription.id}',
            'subscription_id': subscription.id,
            'type': 'deposit',
            'type_label': '정기예금',
            'bank_name': product.kor_co_nm,
            'product_name': product.fin_prdt_nm,
            'fin_prdt_cd': product.fin_prdt_cd,
            'save_trm': option.save_trm,
            'intr_rate': _valid_rate(option.intr_rate),
            'intr_rate2': _valid_rate(option.intr_rate2),
            'rate_type': option.intr_rate_type_nm,
            'reserve_type': None,
            'joined_at': subscription.joined_at,
        })

    saving_subscriptions = (
        SavingSubscription.objects
        .filter(user=user)
        .select_related('option', 'option__product')
    )
    for subscription in saving_subscriptions:
        option = subscription.option
        product = option.product
        products.append({
            'id': f'saving-{subscription.id}',
            'subscription_id': subscription.id,
            'type': 'saving',
            'type_label': '적금',
            'bank_name': product.kor_co_nm,
            'product_name': product.fin_prdt_nm,
            'fin_prdt_cd': product.fin_prdt_cd,
            'save_trm': option.save_trm,
            'intr_rate': _valid_rate(option.intr_rate),
            'intr_rate2': _valid_rate(option.intr_rate2),
            'rate_type': option.intr_rate_type_nm,
            'reserve_type': option.rsrv_type_nm,
            'joined_at': subscription.joined_at,
        })

    products.sort(key=lambda item: item['joined_at'], reverse=True)

    return {
        'items': products,
        'rate_chart': {
            'labels': [item['product_name'] for item in products],
            'base_rates': [item['intr_rate'] or 0 for item in products],
            'prime_rates': [item['intr_rate2'] or item['intr_rate'] or 0 for item in products],
        },
    }


@require_http_methods(['GET', 'POST'])
def signup(request):
    if request.user.is_authenticated:
        return redirect('community:asset_list')
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect('community:asset_list')
    else:
        form = CustomUserCreationForm()
    context = {'form': form}
    return render(request, 'accounts/signup.html', context)

@require_http_methods(['GET', 'POST'])
def login(request):
    if request.user.is_authenticated:
        return redirect('community:asset_list')
    if request.method == 'POST':
        form = AuthenticationForm(request, request.POST)
        if form.is_valid():
            auth_login(request, form.get_user())
            return redirect(request.GET.get('next') or 'community:asset_list')
        else:
            messages.error(request, "아이디 또는 비밀번호가 올바르지 않습니다.")
    else:
        form = AuthenticationForm()
    context = {'form': form}
    return render(request, 'accounts/login.html', context)

@require_POST
def logout(request):
    if request.user.is_authenticated:
        auth_logout(request)
        messages.success(request, "로그아웃되었습니다.")
    return redirect('community:asset_list')

@login_required
@require_http_methods(['GET', 'POST'])
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "비밀번호가 성공적으로 변경되었습니다.")
            return redirect('accounts:profile', user.username)
        else:
            messages.error(request, "입력한 정보를 다시 확인해 주세요.")
    else:
        form = PasswordChangeForm(request.user)
    context = {'form': form}
    return render(request, 'accounts/change_password.html', context)

@login_required
def profile(request, username):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    person = User.objects.get(username=username)
    # 관심 종목 문자열을 리스트로 변환
    interest_list = person.interest_stocks.split(',') if person.interest_stocks else []
    
    # 레벨링 시스템 데이터 추가
    level_map = [
        ('브론즈', 0, 50),
        ('실버', 50, 200),
        ('골드', 200, 500),
        ('플래티넘', 500, 1000),
        ('다이아몬드', 1000, 999999)
    ]
    
    current_level_info = next((x for x in level_map if x[0] == person.level), level_map[0])
    next_level_points = current_level_info[2]
    
    # 진행률 계산
    min_pts = current_level_info[1]
    max_pts = current_level_info[2]
    progress = min(100, max(0, ((person.points - min_pts) / (max_pts - min_pts)) * 100)) if max_pts > min_pts else 100
    min_pts = points_for_level(person.level)
    max_pts = points_for_next_level(person.level)
    next_level_points = None if max_pts is None else max(0, max_pts - person.points)
    progress = 100 if max_pts is None else min(100, max(0, ((person.points - min_pts) / (max_pts - min_pts)) * 100))

    context = {
        'person': person,
        'interest_list': interest_list,
        'posts': person.posts.all(),
        'next_level_points': next_level_points,
        'progress': progress,
    }
    return render(request, 'accounts/profile.html', context)


# --- API Views for Vue.js Frontend ---

from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie

@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def api_signup(request):
    """회원가입 API"""
    serializer = SignupSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        auth_login(request, user)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def api_login(request):
    """로그인 API (Session 기반) — 이메일 또는 username 둘 다 허용"""
    identifier = request.data.get('username') or request.data.get('email', '')
    password   = request.data.get('password', '')

    from django.contrib.auth import authenticate, get_user_model
    _User = get_user_model()

    # 이메일로 조회 후 실제 username으로 인증
    username = identifier
    if '@' in identifier:
        try:
            username = _User.objects.get(email=identifier).username
        except _User.DoesNotExist:
            pass

    user = authenticate(username=username, password=password)

    if user is not None:
        auth_login(request, user)
        return Response(UserSerializer(user).data)

    return Response({"error": "이메일 또는 비밀번호를 확인해주세요."}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_logout(request):
    """로그아웃 API"""
    auth_logout(request)
    return Response({"message": "Logout successful"})


@api_view(['GET'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def api_session_check(request):
    """세션 유효성 확인 API (403 에러 방지용). 앱 로드 시 항상 호출되므로
    여기서 csrftoken 쿠키를 함께 내려보내 이후의 모든 인증된 POST 요청이
    CSRF 검증을 통과하도록 한다."""
    if request.user.is_authenticated:
        serializer = UserSerializer(request.user)
        return Response({
            "isAuthenticated": True,
            "user": serializer.data
        })
    return Response({
        "isAuthenticated": False,
        "user": None
    })


@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def api_user_info(request):
    """현재 로그인한 사용자 정보 조회 및 수정 API"""
    if request.method == 'GET':
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    elif request.method == 'PUT':
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


DIAGNOSTIC_FILE = settings.BASE_DIR.parent / "DB" / "ddokdi_quiz_signup_diagnostic_1_18.json"


def _load_diagnostic_questions():
    """회원가입 레벨 진단 18문항 원본(JSON)을 읽어온다. 정답키 포함."""
    with DIAGNOSTIC_FILE.open(encoding="utf-8-sig") as file:
        return json.load(file)


def _diagnostic_level(correct, total):
    """진단 정답 수 → 레벨 라벨/설명. (18문항 기준 0–5 입문 / 6–10 초급 / 11–14 중급 / 15–18 고급)"""
    if correct <= 5:
        return '입문', '금융 용어가 아직 낯선 단계예요. 기초 개념부터 차근차근 시작해볼까요?'
    if correct <= 10:
        return '초급', '기본기는 갖췄어요. 핵심 개념을 조금만 더 다지면 한층 탄탄해질 거예요.'
    if correct <= 14:
        return '중급', '금융 이해도가 꽤 높아요. 실전 사례와 심화 개념으로 넓혀볼 차례예요.'
    return '고급', '훌륭해요! 대부분의 개념을 이해하고 있어요. 응용·전략 콘텐츠를 추천드릴게요.'


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_diagnostic_questions(request):
    """레벨 진단 18문항 반환 (정답 정보는 제거하고 내려보냄)."""
    questions = _load_diagnostic_questions()
    payload = [
        {
            'id': item['id'],
            'category': item['category'],
            'type': item['type'],
            'level': item['level'],
            'question': item['question'],
            'options': [opt['content'] for opt in item['options']],
        }
        for item in questions
    ]
    return Response({'questions': payload, 'total': len(payload)})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_diagnostic_submit(request):
    """제출 답안을 서버의 정답키와 대조해 채점하고, 레벨을 산정해 사용자에 1회 저장한다.

    요청 형식: { "answers": { "<question_id>": <선택한 0-based 보기 인덱스>, ... } }
    (메인 퀴즈 포인트/지식점수와는 분리 — 여기서는 diagnostic_level/score만 갱신)
    """
    answers = request.data.get('answers') or {}
    if not isinstance(answers, dict):
        return Response({'error': 'answers must be an object'}, status=status.HTTP_400_BAD_REQUEST)

    questions = _load_diagnostic_questions()
    total = len(questions)
    correct = 0
    details = []
    category_stats = {}

    for item in questions:
        qid = str(item['id'])
        # JSON의 answer는 1-based, 프론트가 보내는 인덱스는 0-based
        correct_index = item['answer'] - 1
        selected = answers.get(qid, answers.get(item['id']))
        is_correct = (selected is not None) and (int(selected) == correct_index)
        if is_correct:
            correct += 1

        cat = item['category']
        bucket = category_stats.setdefault(cat, {'total': 0, 'correct': 0})
        bucket['total'] += 1
        bucket['correct'] += int(is_correct)

        details.append({
            'id': item['id'],
            'question': item['question'],
            'is_correct': is_correct,
            'correct_index': correct_index,
            'explanation': item.get('explanation', ''),
        })

    level, message = _diagnostic_level(correct, total)

    user = request.user
    user.diagnostic_level = level
    user.diagnostic_score = correct
    user.save(update_fields=['diagnostic_level', 'diagnostic_score'])

    return Response({
        'score': correct,
        'total': total,
        'level': level,
        'message': message,
        'categories': [
            {'category': c, 'total': v['total'], 'correct': v['correct']}
            for c, v in category_stats.items()
        ],
        'details': details,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_profile(request, username):
    """특정 사용자 프로필 정보 조회 API"""
    from django.contrib.auth import get_user_model
    User = get_user_model()
    person = get_object_or_404(User, username=username)
    serializer = UserSerializer(person)
    
    # 추가 데이터 (게시글 목록 포함)
    data = serializer.data
    from community.serializers import PostSerializer
    posts = person.posts.all()
    data['posts'] = PostSerializer(posts, many=True).data
    data['post_count'] = posts.count()
    data['learning_tier_summary'] = build_learning_tier_summary(person)
    data['financial_products'] = build_financial_product_summary(person)
    
    return Response(data)
