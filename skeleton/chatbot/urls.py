from django.urls import path

from . import views

app_name = 'chatbot'

urlpatterns = [
    # 메인 프로젝트 컨벤션: api/ 프리픽스를 앱 urls 안에서 부여 → 최종 경로 /chatbot/api/chat/
    path('api/chat/', views.api_chat, name='chat'),
]
