from django.urls import path
from . import views

app_name = 'recommend'
urlpatterns = [
    path('api/', views.api_get_recommendations, name='api_get_recommendations'),
    path('api/prescription/token-status/', views.api_token_status, name='api_token_status'),
    path('api/prescription/generate/', views.api_prescription_generate, name='api_prescription_generate'),
    path('api/prescription/history/', views.api_prescription_history, name='api_prescription_history'),
    path('api/prescription/charge-request/', views.api_token_charge_request, name='api_token_charge_request'),
]
