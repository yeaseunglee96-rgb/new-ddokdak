from django.contrib import admin

from .models import ChatMessage, ChatSession, GuardrailLog, KnowledgeDocument


@admin.register(KnowledgeDocument)
class KnowledgeDocumentAdmin(admin.ModelAdmin):
    list_display = ('category', 'title', 'route_name', 'updated_at')
    list_filter = ('category',)
    search_fields = ('title', 'content')


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('session_key', 'created_at')


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('session', 'role', 'action', 'created_at')
    list_filter = ('role', 'action')


@admin.register(GuardrailLog)
class GuardrailLogAdmin(admin.ModelAdmin):
    list_display = ('stage', 'reason', 'session_key', 'created_at')
    list_filter = ('stage',)
