# 똑디(Ddokdi) DB 모델링 — ERD (MySQL 전환판)

> 작성 배경: SQLite → MySQL 전환을 계기로, PDF 명세(`(26_0622) 관통템플릿_[파이썬]_[금융]_[15기]_[13회차].pdf`)의 F1301~F1311 / NF1301~NF1305 요구사항과 현재 코드(9개 Django 앱)를 1:1 대조하여 **재수정이 필요 없도록** 누락분을 모두 반영했다.

## 1. 현재 코드 대비 변경 요약

| 구분 | 모델 | 상태 | 사유 |
|---|---|---|---|
| 기존 유지 | `accounts.User`, `buddy.Pet`, `community.Post`, `finlife.DepositProducts/Options`, `finlife.SavingProducts/Options`, `graph.Concept/UserKnowledge/Relationship`, `recommend.Portfolio` | 변경 없음 | 코드 확인 결과 정상 동작 |
| **신규 추가** | `community.Comment` | **필수** | F1307 "댓글 작성·수정·삭제"가 코드에 전혀 없음 (Post만 존재, Comment 모델·뷰 없음) |
| **신규 추가** | `finlife.DepositSubscription`, `finlife.SavingSubscription` | **필수** | F1302④(가입 상품 목록 필드), F1303-3⑤(가입 시 목록에 추가), F1308③(가입 상품 리스트 출력) 요구사항을 만족할 DB 구조가 없음. 현재는 `User.interest_stocks` 같은 단순 텍스트 필드뿐이라 실제 가입 내역을 못 저장함 |
| **신규 추가** | `commodity.CommodityPrice` | **필수** | F1304(현물 시각화) — TASKS.md 작업1과 동일, 앱 자체가 없음 |
| **신규 추가** | `quiz.QuizQuestion`, `quiz.QuizOption`, `quiz.QuizAttempt` | **신규** | 600문항 고정 문제 은행(`quiz_001_050.json` 등)을 DB에 적재하고, 사용자 풀이 이력을 남겨 `graph.UserKnowledge`(지식 그래프)를 갱신하기 위함. 기존엔 LLM이 매번 즉석 생성한 문제를 세션에만 저장해 풀이 이력이 전혀 남지 않았음 |
| 모델 불필요 | 은행지도(F1306-1) | - | Kakao Maps JS SDK + Places API를 프론트에서 직접 호출 (서버 저장 데이터 없음) |
| 모델 불필요 | `etf` | - | FMP/yfinance 실시간 조회라 영속화 대상 아님 |
| 모델 불필요 | `video`(관심종목) | - | 백엔드 앱 없음, 프론트 LocalStorage로 "나중에 볼 영상/관심 채널" 관리 (F1305 요구사항은 화면 요건이라 DB 불필요) |

> 참고(네이밍 이슈, 기능엔 영향 없음): `portfolio` 앱은 모델이 비어 있고 실제 자산 테이블 `Portfolio`는 `recommend` 앱에 정의돼 있다. 동작에는 문제가 없으나 헷갈리면 `recommend.Portfolio` → 별도 `profile` 앱으로 옮기는 리네이밍은 선택사항으로 남겨둔다.

---

## 2. 전체 ERD

```mermaid
erDiagram
    USER ||--o| PET : "보유"
    USER ||--o| PORTFOLIO : "자산입력"
    USER ||--o{ POST : "작성"
    USER ||--o{ COMMENT : "작성"
    POST ||--o{ COMMENT : "포함"
    USER ||--o{ USERKNOWLEDGE : "이해도측정"
    CONCEPT ||--o{ USERKNOWLEDGE : "측정대상"
    CONCEPT ||--o{ RELATIONSHIP : "from"
    CONCEPT ||--o{ RELATIONSHIP : "to"
    DEPOSITPRODUCTS ||--o{ DEPOSITOPTIONS : "옵션보유"
    SAVINGPRODUCTS ||--o{ SAVINGOPTIONS : "옵션보유"
    USER ||--o{ DEPOSITSUBSCRIPTION : "가입"
    DEPOSITOPTIONS ||--o{ DEPOSITSUBSCRIPTION : "가입대상"
    USER ||--o{ SAVINGSUBSCRIPTION : "가입"
    SAVINGOPTIONS ||--o{ SAVINGSUBSCRIPTION : "가입대상"
    QUIZQUESTION ||--o{ QUIZOPTION : "선택지보유"
    QUIZQUESTION ||--o{ QUIZATTEMPT : "풀이대상"
    QUIZOPTION ||--o{ QUIZATTEMPT : "선택됨"
    USER ||--o{ QUIZATTEMPT : "풀이"
    CONCEPT ||--o{ QUIZQUESTION : "측정개념"

    USER {
        int id PK
        string username
        string password
        string nickname
        string interest_stocks
        string profile_image
        int points
        string level
        int age
        string investment_experience
        string preferred_asset_types
        float knowledge_score
        bool has_pet
        string pet_name
        datetime date_joined
    }

    PET {
        int id PK
        int user_id FK
        string name
        string pet_type
        int level
        int exp
        int affection
        int toys_count
        int toys_earned_today
        date last_toy_date
        json items
        string equipped_item
    }

    PORTFOLIO {
        int id PK
        int user_id FK
        bigint real_estate
        bigint savings
        bigint stocks
        bigint insurance
        datetime updated_at
    }

    POST {
        int id PK
        string asset_id
        string title
        text content
        int author_id FK
        datetime created_at
        datetime updated_at
    }

    COMMENT {
        int id PK
        int post_id FK
        int author_id FK
        text content
        datetime created_at
        datetime updated_at
    }

    CONCEPT {
        int id PK
        string name
        string category
        text description
    }

    USERKNOWLEDGE {
        int id PK
        int user_id FK
        int concept_id FK
        float mastery_level
        int correct_count
        int total_attempts
        datetime last_updated
    }

    RELATIONSHIP {
        int id PK
        int from_concept_id FK
        int to_concept_id FK
        string relation_type
    }

    DEPOSITPRODUCTS {
        int id PK
        string fin_prdt_cd
        string kor_co_nm
        string fin_prdt_nm
        text etc_note
        int join_deny
        text join_member
        text join_way
        text spcl_cnd
    }

    DEPOSITOPTIONS {
        int id PK
        int product_id FK
        string fin_prdt_cd
        string intr_rate_type_nm
        float intr_rate
        float intr_rate2
        int save_trm
    }

    DEPOSITSUBSCRIPTION {
        int id PK
        int user_id FK
        int option_id FK
        datetime joined_at
    }

    SAVINGPRODUCTS {
        int id PK
        string fin_prdt_cd
        string kor_co_nm
        string fin_prdt_nm
        text etc_note
        int join_deny
        text join_member
        text join_way
        text spcl_cnd
    }

    SAVINGOPTIONS {
        int id PK
        int product_id FK
        string fin_prdt_cd
        string intr_rate_type_nm
        string rsrv_type_nm
        float intr_rate
        float intr_rate2
        int save_trm
    }

    SAVINGSUBSCRIPTION {
        int id PK
        int user_id FK
        int option_id FK
        datetime joined_at
    }

    QUIZQUESTION {
        int id PK
        int number
        string category
        string type
        int level
        text question
        int answer_index
        string source_name
        string source_type
        string source_detail
        text explanation
        string weakness
        text feedback
        int concept_id FK
    }

    QUIZOPTION {
        int id PK
        int question_id FK
        int order
        text content
        bool is_correct
    }

    QUIZATTEMPT {
        int id PK
        int user_id FK
        int question_id FK
        int selected_option_id FK
        bool is_correct
        datetime answered_at
    }
```

`commodity.CommodityPrice`는 사용자/타 테이블과 관계가 없는 독립 테이블이라 위 다이어그램에서 분리했다.

```mermaid
erDiagram
    COMMODITYPRICE {
        int id PK
        string asset_type
        date date
        decimal price
    }
```

---

## 3. 신규 모델 상세 명세

### 3.1 `community.Comment` (F1307 댓글 CRUD)
```python
class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]
```
- 작성자 본인만 수정/삭제 가능 → 기존 `Post` 권한 체크 로직과 동일한 패턴 재사용.

### 3.2 `finlife.DepositSubscription` / `SavingSubscription` (F1302/F1303-3/F1308 가입 목록)
```python
class DepositSubscription(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='deposit_subscriptions')
    option = models.ForeignKey(DepositOptions, on_delete=models.CASCADE, related_name='subscriptions')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'option')

class SavingSubscription(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saving_subscriptions')
    option = models.ForeignKey(SavingOptions, on_delete=models.CASCADE, related_name='subscriptions')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'option')
```
- `User`가 아니라 `Options`(가입 기간·금리 옵션 단위)를 참조한 이유: F1303-3③ "가입 기간에 따른 금리 옵션 리스트"가 상품 단위가 아니라 옵션(기간) 단위로 표시되므로, 실제로 어떤 기간·금리로 가입했는지까지 추적해야 F1308④ "금리 그래프"를 정확히 그릴 수 있음.
- 예적금/적금을 분리한 이유: 두 모델의 필드가 달라(적금엔 `rsrv_type_nm`) 단일 FK로 묶으려면 GenericForeignKey가 필요한데, 13회차 규모에선 과설계. 프로필 페이지에서는 두 쿼리셋을 합쳐서 보여주면 됨.

### 3.3 `commodity.CommodityPrice` (F1304 현물 시각화)
```python
class CommodityPrice(models.Model):
    ASSET_CHOICES = [('gold', '금'), ('silver', '은')]
    asset_type = models.CharField(max_length=10, choices=ASSET_CHOICES)
    date = models.DateField()
    price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        unique_together = ('asset_type', 'date')
        indexes = [models.Index(fields=['asset_type', 'date'])]
```
- `price`를 `FloatField`가 아닌 `DecimalField`로 설계 — 시세 데이터는 부동소수점 오차를 피해야 함.

### 3.4 `quiz.QuizQuestion` / `QuizOption` / `QuizAttempt` (퀴즈 문제 은행 + 풀이 이력 → 지식 그래프 연동)

배경: `ddokdi_quiz_v1.json`(전체 600문항)으로 제공되는 고정 문제 은행은 분야 6개(일반/증권/채권/예금·적금/보험/부동산) ×
종류 5개(경제이론/상황판단/지식/사고력/시사) × 레벨 5개(1~5) 조합으로 구성된다. 기획 단계에선 "조합당 4문항 균등"으로
설계됐으나, 실제 적재된 데이터를 확인한 결과 조합별 문항 수는 2~6개로 다소 불균등하다(예: 채권/경제이론은 레벨별 6문항,
채권/사고력은 레벨별 2문항). 총합은 정확히 600문항이며, 이 불균등성 때문에 `(category, type, level)`에 DB 차원의
개수 제약(CHECK 등)을 걸지 않고 `number`(원본 id) UNIQUE만으로 중복 적재를 막는 설계를 그대로 유지한다.
기존 `quiz/views.py`는 `community.llm.generate_quiz()`로 매번 LLM이 즉석 생성한 문제를 **세션에만** 저장하고,
정답 확인 시 `Concept.objects.get_or_create(name=session['quiz_topic'])` → `UserKnowledge.update_mastery()`를
호출하는 구조였다. 이 방식은 같은 문제가 DB에 남지 않아 풀이 이력 자체가 존재하지 않았다. 600문항을 DB에
적재하면 동일한 `get_or_create(name=...)` → `update_mastery()` 패턴을 그대로 재사용하면서, 이번엔 실제
풀이 이력(`QuizAttempt`)이 영구적으로 쌓인다.

```python
# quiz/models.py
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
    number = models.IntegerField(unique=True)  # 원본 JSON의 id (1~600), 중복판별 키
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    level = models.IntegerField()  # 1~5
    question = models.TextField()
    answer_index = models.IntegerField()  # 1-based, QuizOption.is_correct와 동일 정보의 조회 편의용 사본
    source_name = models.CharField(max_length=150, blank=True)
    source_type = models.CharField(max_length=50, blank=True)
    source_detail = models.CharField(max_length=255, blank=True)
    explanation = models.TextField()
    weakness = models.CharField(max_length=255)  # concept.name과 동일값을 보관 (원본 JSON과의 정합성 유지)
    feedback = models.TextField()
    concept = models.ForeignKey(Concept, on_delete=models.SET_NULL, null=True, related_name='quiz_questions')

class QuizOption(models.Model):
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='options')
    order = models.IntegerField()  # 1~4, 지문의 ①②③④와 매칭
    content = models.TextField()
    is_correct = models.BooleanField(default=False)

    class Meta:
        unique_together = ('question', 'order')

class QuizAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_attempts')
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='attempts')
    selected_option = models.ForeignKey(QuizOption, on_delete=models.SET_NULL, null=True, related_name='attempts')
    is_correct = models.BooleanField()
    answered_at = models.DateTimeField(auto_now_add=True)
```

- **왜 `options`를 JSON 배열이 아니라 별도 테이블로 뺐는가**: 이 스키마의 다른 모든 1:N 관계(예: `finlife_depositoptions`)와
  일관성을 맞추고, 추후 "오답률이 가장 높은 선택지" 같은 분석을 옵션 단위로 쿼리할 수 있게 하기 위함.
- **왜 `QuizQuestion.concept`이 핵심인가**: 적재 스크립트가 각 문항의 `vulnerability_analysis.weakness` 값으로
  `Concept.objects.get_or_create(name=weakness, defaults={'category': category, 'description': feedback})`를 호출해
  개념 노드를 만들고 FK로 연결한다. 사용자가 `QuizAttempt`를 생성할 때마다
  `UserKnowledge.objects.get_or_create(user=user, concept=question.concept)` → `update_mastery(is_correct)`를
  그대로 호출하면, 이미 존재하는 지식 그래프 갱신 로직을 한 글자도 바꾸지 않고 재사용할 수 있다.
- **`QuizAttempt`에 `unique_together`를 걸지 않은 이유**: 같은 문제를 여러 번 재도전할 수 있어야 하므로(풀이 *이력*),
  매 풀이마다 새 행을 쌓는 이벤트 로그로 설계했다. 집계(현재 이해도)는 `graph.UserKnowledge`가 담당하고
  `QuizAttempt`는 원본 이벤트만 보존한다.
- **600문항 적재 시 주의**: "분야×종류×레벨마다 정확히 4문항"은 콘텐츠 적재 시점의 데이터 무결성 규칙이라
  DB 제약(CHECK 등)으로 강제하지 않았다. `number`의 `UNIQUE` 제약만으로 중복 적재를 방지한다.

---

## 4. MySQL 전환 가이드

### 4.1 패키지
```
# requirements.txt 추가
mysqlclient==2.2.7
```
Windows에서 `mysqlclient` 빌드가 까다로우면 `PyMySQL==1.1.1`로 대체하고 `config/__init__.py`에 `pymysql.install_as_MySQLdb()`를 추가하는 방식도 가능.

### 4.2 `.env` (skeleton/.env, git에는 추적되지 않음 — 이전에 untrack 처리함)
```
DB_NAME=ddokdi
DB_USER=ddokdi_user
DB_PASSWORD=<발급받은 비밀번호>
DB_HOST=127.0.0.1
DB_PORT=3306
```

### 4.3 `config/settings.py`
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST', '127.0.0.1'),
        'PORT': os.getenv('DB_PORT', '3306'),
        'OPTIONS': {
            'charset': 'utf8mb4',  # 한글/이모지 손실 방지
        },
    }
}
```

### 4.4 MySQL 측 준비 (한글 깨짐 방지를 위해 DB 자체를 utf8mb4로 생성)
```sql
CREATE DATABASE ddokdi CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'ddokdi_user'@'%' IDENTIFIED BY '<비밀번호>';
GRANT ALL PRIVILEGES ON ddokdi.* TO 'ddokdi_user'@'%';
FLUSH PRIVILEGES;
```

### 4.5 INSTALLED_APPS에 `commodity` 추가 후 마이그레이션
```bash
python manage.py makemigrations community finlife commodity quiz
python manage.py migrate
```
`quiz` 앱은 `INSTALLED_APPS`에 이미 등록돼 있으나 `models.py`가 비어 있었으므로 이번이 첫 실제 마이그레이션이다.
모델 적용 후 `quiz_001_050.json` 같은 원본 파일들을 합쳐 fixture(JSON)로 변환하는 적재 스크립트를 작성해
`loaddata`로 600문항을 넣는다 (finlife의 `save_deposit_products` 적재 패턴과 동일하게 `number` UNIQUE 검사로
중복 적재를 막는다).
SQLite의 기존 데이터를 옮기고 싶다면 `python manage.py dumpdata --natural-foreign --natural-primary > backup.json`을 SQLite 엔진으로 먼저 실행한 뒤, MySQL로 엔진을 바꾸고 `migrate` → `loaddata backup.json` 순서로 진행.
