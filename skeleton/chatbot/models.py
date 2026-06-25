from django.db import models


class KnowledgeDocument(models.Model):
    """RAG 색인 단위 문서. 메인 프로젝트의 '서비스 지식'(상품/개념/퀴즈 설명/시세)과
    하드코딩된 기능 가이드만 담는다 — 개인정보(User/Post/Comment/QuizAttempt 등)는 절대 포함하지 않음.
    """

    CATEGORY_CHOICES = [
        ('finlife', '예적금 상품'),
        ('concept', '지식그래프 개념'),
        ('quiz', '퀴즈 문항 설명'),
        ('commodity', '원자재 시세'),
        ('service_guide', '서비스 기능 가이드'),
    ]

    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    source_id = models.CharField(max_length=100)  # 원본 테이블의 PK 또는 가이드 슬러그 (재색인 시 upsert 키)
    title = models.CharField(max_length=200)
    content = models.TextField()
    # service_guide 문서가 navigator.py의 ROUTES 중 어떤 라우트와 연결되는지 (없으면 빈 문자열)
    route_name = models.CharField(max_length=50, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['category', 'source_id'], name='uniq_knowledge_doc'),
        ]
        indexes = [models.Index(fields=['category'])]

    def __str__(self):
        return f"[{self.category}] {self.title}"


class ChatSession(models.Model):
    """대화 묶음. session_key는 프론트가 발급하는 UUID 문자열(로그인 연동 전이라 익명)."""

    session_key = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.session_key


class ChatMessage(models.Model):
    ROLE_CHOICES = [('user', 'user'), ('assistant', 'assistant')]

    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    action = models.CharField(max_length=10, blank=True)  # ANSWER / NAVIGATE / REFUSE (assistant 메시지만)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.role}: {self.content[:30]}"


class GuardrailLog(models.Model):
    """차단된 요청의 감사 로그."""

    STAGE_CHOICES = [('regex', '정규식 즉시차단'), ('llm', 'LLM 분류기')]

    session_key = models.CharField(max_length=64, blank=True)
    message = models.TextField()
    stage = models.CharField(max_length=10, choices=STAGE_CHOICES)
    reason = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.stage}] {self.reason}"
