from django.db import models
from django.conf import settings

from django.utils import timezone

class Pet(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pet')
    name = models.CharField(max_length=50)
    pet_type = models.CharField(max_length=20, default='리트리버')
    level = models.IntegerField(default=1)
    exp = models.IntegerField(default=0)
    affection = models.IntegerField(default=0)
    toys_count = models.IntegerField(default=0) # 보유 중인 장난감 개수
    toys_earned_today = models.IntegerField(default=0) # 오늘 획득한 장난감 개수
    food_count = models.IntegerField(default=0) # 보유 중인 먹이 개수
    food_earned_today = models.IntegerField(default=0) # 오늘 획득한 먹이 개수
    last_toy_date = models.DateField(auto_now_add=True) # 마지막 획득 날짜 (먹이·장난감 공통 일일 리셋 기준)
    items = models.JSONField(default=list, blank=True)
    equipped_item = models.CharField(max_length=50, null=True, blank=True)
    equipped_background = models.CharField(max_length=50, default='background_01')
    
    def __str__(self):
        return f"{self.user.username}'s {self.name}"

    def check_daily_reset(self):
        """날짜가 바뀌었으면 오늘 획득량(먹이·장난감)을 초기화한다."""
        today = timezone.now().date()
        if self.last_toy_date != today:
            self.toys_earned_today = 0
            self.food_earned_today = 0
            self.last_toy_date = today
            self.save()

    def gain_exp(self, amount, affection_amount=0):
        self.exp += amount
        self.affection += affection_amount
        # 레벨업 필요 경험치: 레벨 * 100
        while self.exp >= self.level * 100:
            self.exp -= self.level * 100
            self.level += 1
        self.save()
