from django.contrib.auth.models import AbstractUser
from django.db import models


LEVEL_POINT_THRESHOLDS = [
    0, 50, 120, 220, 350, 520, 720, 950, 1200, 1500,
    1830, 2200, 2600, 3030, 3500, 4000, 4550, 5150, 5800, 6500,
    7250, 8050, 8900, 9800, 10750, 11750, 12800, 13900, 15100, 16400,
]


def calculate_level(points):
    points = max(0, points or 0)
    level = 1
    for index, threshold in enumerate(LEVEL_POINT_THRESHOLDS, start=1):
        if points >= threshold:
            level = index
        else:
            break
    return level


def points_for_level(level):
    level = max(1, min(30, int(level or 1)))
    return LEVEL_POINT_THRESHOLDS[level - 1]


def points_for_next_level(level):
    level = max(1, min(30, int(level or 1)))
    if level >= 30:
        return None
    return LEVEL_POINT_THRESHOLDS[level]


class User(AbstractUser):
    nickname = models.CharField(max_length=150)
    interest_stocks = models.CharField(max_length=255, blank=True)
    profile_image = models.ImageField(upload_to='profile/', blank=True, null=True)
    points = models.IntegerField(default=0)
    level = models.PositiveSmallIntegerField(default=1)

    age = models.IntegerField(null=True, blank=True)
    investment_experience = models.CharField(max_length=50, default='초보')
    preferred_asset_types = models.CharField(max_length=255, blank=True)
    knowledge_score = models.FloatField(default=0.0)

    # 회원가입 직후 레벨 진단(18문항) 결과 — 메인 퀴즈 포인트/지식점수와 분리해 1회 저장
    diagnostic_level = models.CharField(max_length=20, blank=True)
    diagnostic_score = models.IntegerField(null=True, blank=True)

    has_pet = models.BooleanField(default=False)
    pet_name = models.CharField(max_length=50, blank=True, null=True)

    # null=True: 이메일 가입 전환 이전 계정은 이메일이 없을 수 있어 NULL로 둔다(빈 문자열 ''이면
    # 여러 행이 같은 값이 되어 unique 제약과 충돌한다). 신규 가입은 항상 값을 채운다.
    email = models.EmailField(unique=True, null=True, blank=True)
    tokens = models.IntegerField(default=0)
    free_prescriptions_remaining = models.IntegerField(default=5)

    def update_level(self):
        self.level = calculate_level(self.points)
        self.save()
