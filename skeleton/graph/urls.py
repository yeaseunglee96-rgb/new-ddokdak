from django.urls import path
from . import views

app_name = 'graph'
urlpatterns = [
    path('api/', views.api_knowledge_graph, name='api_knowledge_graph'),
]
