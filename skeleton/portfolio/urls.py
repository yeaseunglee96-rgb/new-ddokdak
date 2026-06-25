from django.urls import path
from . import views

app_name = 'portfolio'
urlpatterns = [
    # Template-based routes
    path('', views.index, name='index'),

    # API routes for Vue.js
    path('api/', views.api_portfolio, name='api_portfolio'),
]
