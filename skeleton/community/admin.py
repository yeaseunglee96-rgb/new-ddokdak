from django.contrib import admin
from .models import Comment, DataCard, Poll, Post, Vote


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "asset_id", "author", "created_at")
    list_filter = ("asset_id",)
    search_fields = ("title", "content", "author")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("post", "author", "content", "created_at")
    search_fields = ("content",)


admin.site.register(DataCard)
admin.site.register(Poll)
admin.site.register(Vote)
