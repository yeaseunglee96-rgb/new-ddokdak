from django.db import models
from django.conf import settings
from graph.models import Concept

CATEGORY_CHOICES = [
    ('일반', '일반'), ('증권', '증권'), ('채권', '채권'),
    ('예금/적금', '예금/적금'), ('보험', '보험'), ('부동산', '부동산'),
]
TYPE_CHOICES = [
    ('경제이론', '경제이론'), ('상황판단', '상황판단'), ('지식', '지식'),
    ('사고력', '사고력'), ('시사', '시사'),
]


class QuizQuestion(models.Model):
    """고정 문제 은행 (600문항)"""
    number = models.IntegerField(unique=True)  # 원본 JSON의 id, 중복판별 키
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    level = models.IntegerField()  # 1~5
    question = models.TextField()
    answer_index = models.IntegerField()  # 1-based, QuizOption.is_correct와 동일정보의 조회 편의용 사본
    source_name = models.CharField(max_length=150, blank=True)
    source_type = models.CharField(max_length=50, blank=True)
    source_detail = models.CharField(max_length=255, blank=True)
    explanation = models.TextField()
    weakness = models.CharField(max_length=255)  # concept.name과 동일값, 원본 JSON과의 정합성 유지용 사본
    feedback = models.TextField()
    concept = models.ForeignKey(Concept, on_delete=models.SET_NULL, null=True, blank=True, related_name='quiz_questions')

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f"#{self.number} {self.question[:30]}"


class QuizOption(models.Model):
    """문항당 선택지 (4개)"""
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='options')
    order = models.IntegerField()  # 1~4, 지문의 ①②③④와 매칭
    content = models.TextField()
    is_correct = models.BooleanField(default=False)

    class Meta:
        unique_together = ('question', 'order')
        ordering = ['order']


class QuizAttempt(models.Model):
    """사용자 풀이 이력 (이벤트 로그) — 지식 그래프(graph.UserKnowledge) 갱신의 원천 데이터"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_attempts')
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='attempts')
    selected_option = models.ForeignKey(QuizOption, on_delete=models.SET_NULL, null=True, blank=True, related_name='attempts')
    is_correct = models.BooleanField()
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-answered_at']
