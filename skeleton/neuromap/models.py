from django.conf import settings
from django.db import models


class Concept(models.Model):
    """지식 그래프의 노드. 600개 세부 weakness를 묶은 매크로 개념 (약 50개)."""

    key = models.SlugField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    domain = models.CharField(max_length=30)  # taxonomy.DOMAINS 의 key
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class ConceptRelationship(models.Model):
    """매크로 개념 간의 curated edge. 학습 로드맵 역할을 한다."""

    TYPE_CHOICES = [("prerequisite", "선행 개념"), ("related", "연관 개념")]

    from_concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name="outgoing")
    to_concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name="incoming")
    relation_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="related")

    class Meta:
        unique_together = ("from_concept", "to_concept")

    def __str__(self):
        return f"{self.from_concept.name} -> {self.to_concept.name}"


class QuizQuestion(models.Model):
    """600문항 퀴즈 은행. 메인 프로젝트(13-pjt)의 DB/ddokdi_quiz_corrected_1_600.json을 그대로 적재한다."""

    CATEGORY_CHOICES = [
        ("일반", "일반"), ("증권", "증권"), ("채권", "채권"),
        ("예금/적금", "예금/적금"), ("보험", "보험"), ("부동산", "부동산"),
    ]
    TYPE_CHOICES = [
        ("경제이론", "경제이론"), ("상황판단", "상황판단"), ("지식", "지식"),
        ("사고력", "사고력"), ("시사", "시사"),
    ]

    number = models.IntegerField(unique=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    level = models.IntegerField()
    question = models.TextField()
    answer_index = models.IntegerField()
    explanation = models.TextField()
    weakness = models.CharField(max_length=255)  # 원본 세부 취약점 (질문 단위 인사이트에 사용)
    feedback = models.TextField()
    concept = models.ForeignKey(Concept, on_delete=models.SET_NULL, null=True, blank=True, related_name="quiz_questions")

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return f"#{self.number} {self.question[:30]}"


class QuizOption(models.Model):
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name="options")
    order = models.IntegerField()
    content = models.TextField()
    is_correct = models.BooleanField(default=False)

    class Meta:
        unique_together = ("question", "order")
        ordering = ["order"]


class UserConceptKnowledge(models.Model):
    """사용자별 매크로 개념 이해도. 그래프 노드의 크기/색을 결정한다."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="concept_knowledge")
    concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name="user_knowledge")
    mastery_level = models.FloatField(default=0.0)
    correct_count = models.IntegerField(default=0)
    total_attempts = models.IntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "concept")

    def update_mastery(self, is_correct: bool):
        self.total_attempts += 1
        if is_correct:
            self.correct_count += 1
        self.mastery_level = self.correct_count / self.total_attempts
        self.save()


class QuizAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="neuromap_quiz_attempts")
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name="attempts")
    selected_option = models.ForeignKey(QuizOption, on_delete=models.SET_NULL, null=True, blank=True, related_name="attempts")
    is_correct = models.BooleanField()
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-answered_at"]


class VideoSegment(models.Model):
    """지정한 유튜브 재생목록의 자막을 구간별로 분류해 매크로 개념에 매칭한 결과.

    fetch_video_segments 커맨드가 자막을 30~60초 구간으로 묶어 채워 넣는다.
    한 개념에 여러 구간이 매칭될 수 있어 score(키워드 매치 수)로 순위를 매긴다.
    """

    concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name="video_segments")
    video_id = models.CharField(max_length=20)
    video_title = models.CharField(max_length=255)
    start_seconds = models.IntegerField()
    end_seconds = models.IntegerField(default=0)  # 임베드 플레이어를 이 구간에서 끝내기 위한 값
    text = models.TextField()  # 디버깅/검증용 자막 원문 구간
    score = models.IntegerField(default=0)  # 키워드 매치 점수 (높을수록 그 개념과 더 관련)
    label = models.CharField(max_length=100, blank=True)  # 이 구간을 대표하는 키워드 ("OOO 핵심 포인트" 표시용)

    class Meta:
        ordering = ["-score"]
        indexes = [models.Index(fields=["concept", "-score"])]

    def __str__(self):
        return f"{self.video_title} @ {self.start_seconds}s -> {self.concept.name}"
