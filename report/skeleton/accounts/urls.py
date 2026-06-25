from django.urls import path

from . import views

urlpatterns = [
    path("session/", views.api_session_check),
    path("signup/", views.api_signup),
    path("login/", views.api_login),
    path("logout/", views.api_logout),
]
