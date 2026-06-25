"""
독립 프로토타입용 최소 세션 인증.
FinGuard_Dev_version의 accounts.User(커스텀 필드)는 가져오지 않고 Django 기본 auth.User만 사용한다.
병합 시에는 이 앱을 버리고 FinGuard의 accounts 앱/스토어를 그대로 쓰면 된다.
"""
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(['GET'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def api_session_check(request):
    """앱 로드시 호출 — csrftoken 쿠키를 발급하는 유일한 엔드포인트."""
    if request.user.is_authenticated:
        return Response({'authenticated': True, 'username': request.user.username})
    return Response({'authenticated': False, 'username': None})


@api_view(['POST'])
@permission_classes([AllowAny])
def api_login(request):
    username = request.data.get('username', '')
    password = request.data.get('password', '')
    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response({'detail': '아이디 또는 비밀번호가 올바르지 않습니다.'}, status=400)
    login(request, user)
    return Response({'authenticated': True, 'username': user.username})


@api_view(['POST'])
def api_logout(request):
    logout(request)
    return Response({'authenticated': False})
