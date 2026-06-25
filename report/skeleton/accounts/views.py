from django.contrib.auth import authenticate, get_user_model, login, logout
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

User = get_user_model()


@api_view(["GET"])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def api_session_check(request):
    """매 앱 로드 시 호출. csrftoken 쿠키를 심어주는 유일한 endpoint."""
    if request.user.is_authenticated:
        return Response({"username": request.user.username})
    return Response({"username": None})


@api_view(["POST"])
@permission_classes([AllowAny])
def api_signup(request):
    username = request.data.get("username", "").strip()
    password = request.data.get("password", "")
    if not username or not password:
        return Response({"detail": "username, password 필수"}, status=400)
    if User.objects.filter(username=username).exists():
        return Response({"detail": "이미 존재하는 사용자입니다."}, status=400)
    user = User.objects.create_user(username=username, password=password)
    login(request, user)
    return Response({"username": user.username})


@api_view(["POST"])
@permission_classes([AllowAny])
def api_login(request):
    username = request.data.get("username", "").strip()
    password = request.data.get("password", "")
    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response({"detail": "아이디 또는 비밀번호가 올바르지 않습니다."}, status=401)
    login(request, user)
    return Response({"username": user.username})


@api_view(["POST"])
@permission_classes([AllowAny])
def api_logout(request):
    logout(request)
    return Response({"detail": "ok"})
