from django.urls import path
from . import views

app_name = 'accounts'
urlpatterns = [
    # Template-based routes
    path('signup/', views.signup, name='signup'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('password/', views.change_password, name='change_password'),
    path('profile/<str:username>/', views.profile, name='profile'),

    # API routes for Vue.js
    path('api/signup/', views.api_signup, name='api_signup'),
    path('api/login/', views.api_login, name='api_login'),
    path('api/logout/', views.api_logout, name='api_logout'),
    path('api/session-check/', views.api_session_check, name='api_session_check'),
    path('api/user/', views.api_user_info, name='api_user_info'),
    path('api/diagnostic/', views.api_diagnostic_questions, name='api_diagnostic_questions'),
    path('api/diagnostic/submit/', views.api_diagnostic_submit, name='api_diagnostic_submit'),
    path('api/profile/<str:username>/', views.api_profile, name='api_profile'),
]
