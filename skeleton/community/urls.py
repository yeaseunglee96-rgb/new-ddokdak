from django.urls import include, path
from rest_framework.routers import DefaultRouter
from . import views
from .api import CommentViewSet, DataCardViewSet, PollViewSet, PostViewSet

router = DefaultRouter()
router.register('posts', PostViewSet, basename='community-post')
router.register('comments', CommentViewSet, basename='community-comment')
router.register('polls', PollViewSet, basename='community-poll')
router.register('data-cards', DataCardViewSet, basename='community-data-card')

app_name = "community"
urlpatterns = [
    # Template-based routes
    path("", views.asset_list, name="asset_list"),
    path("<str:asset_id>/", views.board, name="board"),
    path("<str:asset_id>/create/", views.post_create, name="post_create"),
    path("<str:asset_id>/<int:post_id>/", views.post_detail, name="post_detail"),
    path("<str:asset_id>/<int:post_id>/update/", views.post_update, name="post_update"),
    path("<str:asset_id>/<int:post_id>/delete/", views.post_delete, name="post_delete"),
    path("analysis/<str:username>/", views.investment_analysis, name="investment_analysis"),

    # API routes for Vue.js
    path("api/", include(router.urls)),
    path("api/assets/", views.api_asset_list, name="api_asset_list"),
    path("api/<str:asset_id>/", views.api_board, name="api_board"),
    path("api/<str:asset_id>/<int:post_id>/", views.api_post_detail, name="api_post_detail"),
    path("api/analysis/<str:username>/", views.api_investment_analysis, name="api_investment_analysis"),
]
