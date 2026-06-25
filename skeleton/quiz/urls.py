from django.urls import path
from . import views

app_name = 'quiz'
urlpatterns = [
    # Template-based routes
    path('', views.index, name='index'),
    path('check/', views.check_answer, name='check_answer'),

    # API routes for Vue.js
    path('api/', views.api_quiz_generate, name='api_quiz_generate'),
    path('api/check/', views.api_quiz_check, name='api_quiz_check'),
]
