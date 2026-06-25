from django.db import models
from django.conf import settings


class Post(models.Model):
    """금융 자산별 토론 게시글"""
    POST_TYPES = [
        ('discussion', '일반 토론'),
        ('journal', '투자 처방 후기'),
        ('poll', '투자 종목 투표'),
    ]

    asset_id = models.CharField(max_length=50)  # JSON 자산 id와 매칭
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='community/posts/', blank=True, null=True)
    post_type = models.CharField(max_length=20, choices=POST_TYPES, default='discussion')
    diagnosis_codes = models.JSONField(default=list, blank=True)
    knowledge_tags = models.ManyToManyField(
        'graph.Concept', related_name='community_posts', blank=True
    )
    author_mastery_snapshot = models.FloatField(default=0.0)
    view_count = models.PositiveIntegerField(default=0)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='posts')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class PostLike(models.Model):
    """게시글 좋아요."""
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='community_post_likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['post', 'user'], name='unique_community_post_like')
        ]

    def __str__(self):
        return f"{self.user} likes {self.post_id}"


class Comment(models.Model):
    """게시글 댓글"""
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField()
    author_mastery_snapshot = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author} - {self.content[:20]}"


class DataCard(models.Model):
    """게시글에 첨부하는 금융상품·종목·교육자료 진단 카드."""
    CARD_TYPES = [
        ('deposit', '예금'),
        ('saving', '적금'),
        ('stock', '주식/ETF'),
        ('dart', 'DART 공시'),
        ('news', '금융 뉴스'),
        ('video', '교육 영상'),
        ('prescription', '오늘의 학습 처방'),
    ]

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='data_cards')
    card_type = models.CharField(max_length=20, choices=CARD_TYPES)
    external_id = models.CharField(max_length=120, blank=True)
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=200, blank=True)
    url = models.CharField(max_length=500, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.card_type}] {self.title}"


class Poll(models.Model):
    """매수/매도/관망 3개 선택지를 사용하는 게시글 투표."""
    post = models.OneToOneField(Post, on_delete=models.CASCADE, related_name='poll')
    question = models.CharField(max_length=200)
    closes_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_closed(self):
        from django.utils import timezone
        return bool(self.closes_at and self.closes_at <= timezone.now())


class Vote(models.Model):
    CHOICES = [('agree', '찬성'), ('disagree', '반대')]

    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name='votes')
    voter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='community_votes')
    choice = models.CharField(max_length=10, choices=CHOICES)
    mastery_snapshot = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['poll', 'voter'], name='unique_poll_vote')
        ]
