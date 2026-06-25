from django.urls import path
from . import views

app_name = 'etf'
urlpatterns = [
    # API routes for Vue.js (Must come first to avoid conflict with dynamic strings)
    path('api/overview/', views.api_market_overview, name='api_market_overview'),
    path('api/', views.api_etf_list, name='api_etf_list'),
    path('api/<str:ticker_symbol>/', views.api_etf_detail, name='api_etf_detail'),

    # Template-based routes (SSR)
    path('', views.index, name='index'),
    path('<str:ticker_symbol>/', views.detail, name='detail'),
]
