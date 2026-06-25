from django.db import models
from django.conf import settings

class Concept(models.Model):
    """금융 개념 노드 (예: 인플레이션, ETF, 공매도 등)"""
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=50) # 거시경제, 주식 기초, 절세 등
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name

class UserKnowledge(models.Model):
    """사용자별 개념 이해도 (간선 강도)"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='knowledge')
    concept = models.ForeignKey(Concept, on_delete=models.CASCADE)
    mastery_level = models.FloatField(default=0.0) # 0.0 ~ 1.0 (이해도 강도)
    correct_count = models.IntegerField(default=0)
    total_attempts = models.IntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'concept')

    def update_mastery(self, is_correct):
        self.total_attempts += 1
        if is_correct:
            self.correct_count += 1
        
        # 이해도 계산 (간단한 지수 이동 평균 또는 정답률 기반)
        self.mastery_level = self.correct_count / self.total_attempts
        self.save()
        
        # 전역 사용자 지식 점수 업데이트
        user = self.user
        user.knowledge_score = user.knowledge.aggregate(models.Avg('mastery_level'))['mastery_level__avg'] or 0.0
        user.save()

class Relationship(models.Model):
    """개념 간의 관계 (예: 주식 -> ETF)"""
    from_concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name='from_relationships')
    to_concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name='to_relationships')
    relation_type = models.CharField(max_length=50, default='related') # 상위, 하위, 관련 등

    class Meta:
        unique_together = ('from_concept', 'to_concept')

    def __str__(self):
        return f"{self.from_concept.name} -> {self.to_concept.name}"
