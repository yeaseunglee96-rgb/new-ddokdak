from django.contrib import admin
from .models import QuizQuestion, QuizOption, QuizAttempt


class QuizOptionInline(admin.TabularInline):
    model = QuizOption
    extra = 0


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ("number", "category", "type", "level", "question")
    list_filter = ("category", "type", "level")
    search_fields = ("question", "weakness")
    inlines = [QuizOptionInline]


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "question", "is_correct", "answered_at")
    list_filter = ("is_correct",)
