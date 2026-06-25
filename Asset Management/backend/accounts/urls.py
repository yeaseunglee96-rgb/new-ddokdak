from django.urls import path

from . import views

urlpatterns = [
    path('session/', views.api_session_check, name='api_session_check'),
    path('login/', views.api_login, name='api_login'),
    path('logout/', views.api_logout, name='api_logout'),
]
