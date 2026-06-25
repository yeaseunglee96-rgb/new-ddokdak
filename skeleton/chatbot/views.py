from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt

from .serializers import ChatRequestSerializer
from .services import chat_service


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def api_chat(request):
    """POST /chatbot/api/chat/ — 챗봇 한 턴 처리.

    메인 프로젝트는 전역 ``IsAuthenticatedOrReadOnly`` + ``SessionAuthentication``이라
    ``AllowAny``/``csrf_exempt``가 없으면 비로그인 사용자의 POST가 항상 403이 난다
    (accounts.views.api_login/api_signup과 동일한 이유로 같은 데코레이터를 쓴다).
    """
    serializer = ChatRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    # 로그인 사용자면 개인화 컨텍스트를 자동으로 채운다(비로그인이면 빈 dict 그대로).
    user_context = data.get('user_context') or {}
    if request.user.is_authenticated:
        user_context.setdefault('nickname', request.user.nickname)
        user_context.setdefault('level', request.user.level)
        user_context.setdefault('points', request.user.points)
        user_context.setdefault('investment_experience', request.user.investment_experience)

    result = chat_service.handle_message(
        message=data['message'],
        session_id=data.get('session_id'),
        user_context=user_context,
    )
    return Response(result, status=status.HTTP_200_OK)
