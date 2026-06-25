from django.urls import path

from . import views

urlpatterns = [
    path("", views.api_graph),
    path("concept/history/", views.api_concept_history),
    path("concept/videos/", views.api_concept_videos),
    path("quiz/question/", views.api_quiz_question),
    path("quiz/answer/", views.api_quiz_answer),
]
