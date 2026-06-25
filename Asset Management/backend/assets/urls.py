from django.urls import path

from . import views

urlpatterns = [
    path('', views.asset_list_create, name='asset_list_create'),
    path('<int:pk>/', views.asset_detail, name='asset_detail'),
    path('ocr/upload/', views.ocr_upload, name='ocr_upload'),
    path('ocr/confirm/', views.ocr_confirm, name='ocr_confirm'),
    path('dashboard/', views.dashboard, name='asset_dashboard'),
]
