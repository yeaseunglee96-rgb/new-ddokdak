from django.urls import path
from . import views

app_name = 'maps'
urlpatterns = [
    path('api/directions/', views.directions, name='directions'),
]
