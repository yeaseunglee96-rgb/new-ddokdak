<div align="center">

# 💊 똑닥 &nbsp;`Ddokdak`

### 지식 그래프 기반 AI 금융 코칭 플랫폼

*"내 손 안의 금융 주치의 — 퀴즈로 배우고, AI로 진단받고, 처방전을 받다"*

<br/>

<!-- 사용 언어 -->
![Python](https://img.shields.io/badge/Python_3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)

<br/>

<!-- 프레임워크 / 라이브러리 -->
![Django](https://img.shields.io/badge/Django_5.2-092E20?style=flat-square&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-red?style=flat-square&logo=django&logoColor=white)
![Vue.js](https://img.shields.io/badge/Vue_3-4FC08D?style=flat-square&logo=vuedotjs&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS_v4-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)
![Pinia](https://img.shields.io/badge/Pinia-FFD859?style=flat-square&logo=pinia&logoColor=black)
![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?style=flat-square&logo=chartdotjs&logoColor=white)
![D3.js](https://img.shields.io/badge/D3--force-F9A03C?style=flat-square&logo=d3dotjs&logoColor=white)

<!-- DB / 인프라 -->
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL_8-4479A1?style=flat-square&logo=mysql&logoColor=white)

<!-- AI -->
![Upstage](https://img.shields.io/badge/Upstage_Solar-6C47FF?style=flat-square&logoColor=white)
![GMS](https://img.shields.io/badge/GMS_(SSAFY_LLM)-009DDC?style=flat-square&logoColor=white)

<!-- 외부 API -->
![Yahoo Finance](https://img.shields.io/badge/Yahoo_Finance-6001D2?style=flat-square&logo=yahoo&logoColor=white)
![YouTube](https://img.shields.io/badge/YouTube_Data_API-FF0000?style=flat-square&logo=youtube&logoColor=white)
![Kakao](https://img.shields.io/badge/Kakao_Maps-FFCD00?style=flat-square&logo=kakao&logoColor=black)
![Naver](https://img.shields.io/badge/Naver_News_API-03C75A?style=flat-square&logo=naver&logoColor=white)

</div>

---

## 📁 프로젝트 구조

```
💊 Ddokdak/
│
├── 🐍 skeleton/                     Python 3.11 · Django 5.2 · DRF
│   │
│   ├── 📂 config/                   ⚙️  Django 설정 · URL 라우팅 · DB 스위치
│   │
│   ├── 📂 accounts/                 🔐 커스텀 유저 모델 (points · level · knowledge_score)
│   ├── 📂 assets/                   💼 자산 포트폴리오 등록 · 관리
│   ├── 📂 buddy/                    🐕 AI Buddy 캐릭터 · 뉴스 요약 · 보상 시스템
│   ├── 📂 chatbot/                  🤖 GMS 기반 자연어 커맨드 에이전트
│   ├── 📂 commodity/                📈 금·은·코인·REIT ETF 시세 (Yahoo Finance)
│   ├── 📂 community/                💬 자산별 게시판 · 댓글 · AI 모더레이션
│   ├── 📂 etf/                      📊 주식·ETF 실시간 시세 · AI 코멘트 캐시
│   ├── 📂 finlife/                  🏦 금융감독원 예금·적금 상품 비교
│   ├── 📂 graph/                    🕸️  지식 그래프 · Mastery 점수 계산
│   ├── 📂 maps/                     🗺️  Kakao Maps 주변 은행 탐색
│   ├── 📂 neuromap/                 🧠 D3-force 지식 그래프 시각화 데이터
│   ├── 📂 quiz/                     📝 600문항 고정 문제 은행 · 풀이 이력
│   └── 📂 recommend/                💡 AI 처방전 · 포트폴리오 분석
│
├── ⚡ frontend/                      TypeScript · Vue 3 · Vite · Tailwind CSS v4
│   ├── 📄 vite.config.ts            🔒 Reverse Proxy 설정 (보안 · CORS 격리)
│   └── 📂 src/
│       ├── 📂 views/                🖼️  페이지 컴포넌트 (라우트 단위)
│       ├── 📂 components/           🧩 공통 · 기능별 재사용 컴포넌트
│       ├── 📂 stores/               🗄️  Pinia 전역 상태 관리
│       ├── 📂 api/                  🔌 axios 인스턴스 · 엔드포인트 래퍼
│       ├── 📂 router/               🛣️  Vue Router · 인증 가드
│       └── 📂 assets/css/           🎨 Tailwind CSS v4 · @theme · 전역 스타일
│
├── 📂 DB/                           ERD (Mermaid) · MySQL 전환 가이드
├── 📂 Design/                       디자인 시스템 · UI 산출물
└── 📂 Sprint Planning/              기획서 · 스프린트 일정
```

---

> **"내 손 안의 금융 주치의, 똑닥"**  
> 똑닥은 중장년층과 금융 입문자를 위해 복잡한 금융 데이터를 쉽게 풀어내고,  
> 퀴즈 기반 학습 데이터와 자산 데이터를 함께 분석해 **개인 맞춤형 자산 처방전과 투자 인사이트**를 제공하는 AI 에이전트 서비스입니다.  
> AI 챗봇 어시스턴트는 **똑디(Ddokdi)** 라는 이름으로 사용자를 안내합니다.

---

## 팀 구성 및 역할 분담

| 이름 | 역할 | 담당 영역 |
|:---:|:---:|:---|
| **박준형** | Backend · AI 학습 | Django 앱 설계 및 API 개발, AI/LLM 연동 (Upstage Solar · GMS), 퀴즈-지식그래프 파이프라인, ETF/주식 시세 연동, 처방전 알고리즘, AI Buddy 캐릭터 시스템 |
| **이예승** | API · Frontend · 게시글 · DB | Vue 3 SPA 전체 설계 및 구현, 커뮤니티/게시글 CRUD, ERD 설계·DB 모델링, 금융상품 비교 API 연동, 자산 포트폴리오 대시보드, UI/UX 디자인 시스템 |

---

## 기술 스택

| 분류 | 기술 |
|:---:|:---|
| **Frontend** | Vue 3, TypeScript, Vite, Tailwind CSS v4, Pinia, Vue Router, Chart.js, D3-force, v-network-graph |
| **Backend** | Django 5.2, Django REST Framework (DRF), django-cors-headers |
| **AI / LLM** | Upstage Solar (OpenAI 호환), GMS (SSAFY Gateway) |
| **DB** | SQLite (개발) · MySQL 8 (배포), django-environ (.env 분리) |
| **외부 데이터** | Yahoo Finance (주식·ETF·코인·REIT), 금융감독원 금융상품 API, Naver 뉴스 API, YouTube Data API v3, Kakao Maps JS SDK |

---

## 시스템 아키텍처

```
┌─────────────────────────────────────────────────────────────┐
│                     Browser (Port 5173)                     │
│  ┌──────────────────────────────────────────────────────┐   │
│  │             Vue 3 SPA  (Vite Dev Server)             │   │
│  │  Pinia Store │ Vue Router │ Chart.js │ D3-force      │   │
│  └────────────────────┬─────────────────────────────────┘   │
│                       │ Vite Proxy (역방향 프록시)           │
└───────────────────────┼─────────────────────────────────────┘
                        │ HTTP  /api/*  →  :8000
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              Django 5.2 (Port 8000)                         │
│  ┌──────┐ ┌───────┐ ┌───────┐ ┌────────┐ ┌─────────────┐  │
│  │ auth │ │ quiz  │ │ graph │ │finlife │ │  community  │  │
│  ├──────┤ ├───────┤ ├───────┤ ├────────┤ ├─────────────┤  │
│  │buddy │ │  etf  │ │assets │ │commodi-│ │  recommend  │  │
│  │      │ │       │ │       │ │ty      │ │             │  │
│  └──────┘ └───────┘ └───────┘ └────────┘ └─────────────┘  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │       chatbot · neuromap · maps · portfolio          │   │
│  └──────────────────────────────────────────────────────┘   │
│                        │                                     │
│  ┌─────────────────────┤──────────────────────────────┐     │
│  │     SQLite / MySQL  │  Upstage Solar / GMS LLM     │     │
│  └─────────────────────┴──────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### 앱별 책임

| Django 앱 | 역할 |
|:---|:---|
| `accounts` | 커스텀 유저 모델 (points · level · knowledge_score · pet 필드 포함), JWT-세션 인증 |
| `quiz` | 600문항 고정 문제 은행 (QuizQuestion/Option/Attempt), 풀이 이력 → 지식 그래프 갱신 파이프라인 |
| `graph` | 금융 개념 노드(Concept) · 관계(Relationship) · 이해도(UserKnowledge) 관리, Mastery 점수 계산 |
| `recommend` | 포트폴리오 AI 처방전 생성, 자산 비중 분석, Toss/Yahoo 시세 연동 |
| `etf` | Yahoo Finance 기반 주식·ETF 실시간 조회, AI 코멘트 캐시 |
| `finlife` | 금융감독원 예금·적금 상품 데이터 수집·조회·비교 |
| `commodity` | 금·은·가상화폐·REIT ETF 시세 (Yahoo Finance, 5분 캐시) |
| `community` | 자산별 게시판, Post·Comment CRUD, 좋아요, AI 부적절 댓글 필터 |
| `buddy` | 반려 캐릭터 시스템, 상점, 금융 뉴스 요약, 보상(먹이·장난감) 지급 |
| `chatbot` | GMS LLM 기반 자연어 문진·내비게이션 에이전트 |
| `neuromap` | D3-force 지식 그래프 시각화 데이터 제공 |
| `maps` | Kakao Maps 기반 주변 은행 탐색 |
| `assets` | 자산 포트폴리오 등록·관리 (부동산·예적금·주식·보험) |

---

## 보안 설계

### 1. Vite Reverse Proxy — CORS 격리 및 동일 출처 보장

```typescript
// frontend/vite.config.ts
server: {
  proxy: {
    '^/(accounts|community|etf|quiz|buddy|graph|recommend|finlife|commodity|...)/api': {
      target: 'http://127.0.0.1:8000',
      changeOrigin: true,
      secure: false,
    },
    '/static': { target: 'http://127.0.0.1:8000', changeOrigin: true },
    '/media':  { target: 'http://127.0.0.1:8000', changeOrigin: true },
  }
}
```

Vite 개발 서버가 **역방향 프록시(Reverse Proxy)** 로 동작하여 프론트(:5173)의 `/api/*` 요청을 Django(:8000)로 포워딩합니다.

- **CORS 우회가 아닌 구조적 격리**: 브라우저 입장에서 프론트와 백엔드가 **동일 출처(same-origin)**로 보입니다. Django에서 `CORS_ALLOWED_ORIGINS`를 열어둘 필요 없이 개발 환경이 프로덕션 구조와 동일하게 동작합니다.
- **직접 접근 차단**: 브라우저에서 `http://127.0.0.1:8000`으로의 직접 호출은 CORS에 의해 차단되므로, **반드시 Vite 프록시를 경유해야만 API에 접근할 수 있습니다.**
- **외부 노출 없음**: Django 포트(8000)는 로컬호프 바인딩으로 외부에 노출되지 않습니다.

### 2. CSRF 이중 보호

```python
# accounts/views.py
@ensure_csrf_cookie
def api_session_check(request):
    ...
```

- 앱 최초 진입 시 `api_session_check`가 `csrftoken` 쿠키를 강제 설정합니다.
- 모든 `POST/PUT/DELETE` 요청은 Django의 CSRF 미들웨어를 통과해야 하며, 프록시를 거치지 않은 직접 요청은 CSRF 토큰 불일치로 403을 반환합니다.
- `CSRF_TRUSTED_ORIGINS`는 Vite 개발 포트(5173)로만 제한되어 있습니다.

### 3. 인증 · 권한 분리

- **세션 기반 인증**: Django 세션 쿠키 + CSRF 이중 검증으로 XSS·CSRF 방어
- **객체 단위 권한**: 게시글 수정/삭제는 `request.user == post.author` 검사, 타 사용자 데이터 조회 불가
- **포인트/레벨 신뢰 경계**: `knowledge_score`는 `UserKnowledge.update_mastery()`를 통해서만 갱신되며, 직접 쓰기 엔드포인트가 없습니다.
- **비밀 정보 분리**: API 키(Upstage, GMS, Naver, YouTube, Kakao)는 `.env`로 관리되며 Git에 추적되지 않습니다.

### 4. AI 콘텐츠 안전성

- **게시글 댓글 모더레이션**: 커뮤니티 댓글 작성 시 LLM이 부적절 금융 정보(불법 투자, 사기)를 판단하고 게시 차단
- **LLM 출력 캐싱**: ETF 분석 코멘트, 처방전 등 LLM 결과는 Django 캐시(24시간)에 저장하여 동일 입력에 대한 과도한 API 호출 방지

---

## ERD (Entity-Relationship Diagram)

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
    CONCEPT ||--o{ QUIZQUESTION : "측정개념"
    DEPOSITPRODUCTS ||--o{ DEPOSITOPTIONS : "옵션보유"
    SAVINGPRODUCTS ||--o{ SAVINGOPTIONS : "옵션보유"
    USER ||--o{ DEPOSITSUBSCRIPTION : "가입"
    DEPOSITOPTIONS ||--o{ DEPOSITSUBSCRIPTION : "가입대상"
    USER ||--o{ SAVINGSUBSCRIPTION : "가입"
    SAVINGOPTIONS ||--o{ SAVINGSUBSCRIPTION : "가입대상"
    QUIZQUESTION ||--o{ QUIZOPTION : "선택지보유"
    QUIZQUESTION ||--o{ QUIZATTEMPT : "풀이대상"
    USER ||--o{ QUIZATTEMPT : "풀이"

    USER {
        int id PK
        string username
        string nickname
        int points
        string level
        int age
        string investment_experience
        float knowledge_score
        bool has_pet
        datetime date_joined
    }
    PET {
        int id PK
        int user_id FK
        string name
        string pet_type
        int level
        int affection
        int toys_count
        json items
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
        int like_count
        int view_count
        datetime created_at
    }
    COMMENT {
        int id PK
        int post_id FK
        int author_id FK
        text content
        datetime created_at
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
    QUIZQUESTION {
        int id PK
        int number
        string category
        string type
        int level
        text question
        int answer_index
        string weakness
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
    DEPOSITPRODUCTS {
        int id PK
        string fin_prdt_cd
        string kor_co_nm
        string fin_prdt_nm
        float max_intr_rate2
    }
    DEPOSITOPTIONS {
        int id PK
        int product_id FK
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
    }
    SAVINGOPTIONS {
        int id PK
        int product_id FK
        float intr_rate2
        int save_trm
    }
    SAVINGSUBSCRIPTION {
        int id PK
        int user_id FK
        int option_id FK
        datetime joined_at
    }
    RELATIONSHIP {
        int id PK
        int from_concept_id FK
        int to_concept_id FK
        string relation_type
    }
```

> 전체 상세 명세 및 MySQL 전환 가이드: [`DB/ERD.md`](DB/ERD.md)

---

## AI 활용 내역

### 1. LLM 연동 구조

| 공급자 | 사용 영역 | 모델 |
|:---|:---|:---|
| **Upstage Solar** | 처방전 생성, 퀴즈 생성, 뉴스 요약, OCR | `solar-pro` |
| **GMS (SSAFY Gateway)** | AI 챗봇, ETF 코멘트, 댓글 모더레이션 | OpenAI 호환 |

```
LLM 요청 흐름
─────────────────────────────────────────────────────
사용자 입력
  └─→ Django View (캐시 확인)
        ├─ 캐시 HIT  → 즉시 반환 (LLM 호출 0회)
        └─ 캐시 MISS → LLM API 호출
                         └─→ 결과 캐시 저장 (24h)
                               └─→ 응답 반환
```

### 2. 기능별 AI 활용

#### ① AI 처방전 (recommend 앱)
- 사용자의 `Portfolio`(자산 비중), `UserKnowledge`(개념별 이해도), `knowledge_score`(종합 점수)를 컨텍스트로 LLM에 전달
- 투자 성향 × 자산 편중도 × 취약 지식 분야를 종합해 **단계별 리밸런싱 액션 플랜** 생성
- Toss API + Yahoo Finance API로 실시간 시세를 가져와 처방전에 연계

#### ② AI Buddy 챗봇 (chatbot 앱)
- 자연어 입력 → 서비스 액션(화면 이동, ETF 검색, 채널 저장 등)으로 변환하는 **커맨드 에이전트**
- GMS LLM에 라우팅 의도 분류 프롬프트를 전달하고, 응답 JSON을 파싱해 Vue Router 액션으로 실행

#### ③ 퀴즈-지식 그래프 파이프라인
```
QuizAttempt 생성
  └─→ question.concept 조회
        └─→ UserKnowledge.update_mastery(is_correct)
              └─→ mastery_level 재계산 (지수 이동 평균)
                    └─→ knowledge_score 집계 (accounts.User 갱신)
                          └─→ 지식 그래프 노드 크기·색상 실시간 반영
```
- 600문항 고정 문제 은행은 **Upstage Solar로 일괄 생성** 후 JSON으로 적재
- 문항별 `weakness` 필드가 `Concept.name`과 1:1 매핑되어 퀴즈 결과가 자동으로 지식 그래프에 반영

#### ④ 금융 뉴스 요약 (buddy 앱)
- Naver 뉴스 API로 최신 금융 기사를 수집
- LLM이 사용자 수준(`knowledge_score`)에 맞춰 핵심만 2~3문장으로 요약

#### ⑤ 댓글 콘텐츠 모더레이션 (community 앱)
- 댓글 작성 시 GMS LLM이 불법 투자 권유·보이스피싱 등 유해 금융 정보를 감지
- 위험 콘텐츠로 판정되면 게시 차단 및 경고 메시지 반환

#### ⑥ ETF/주식 AI 코멘트 (etf 앱)
- 종목명·현재가·변동률을 컨텍스트로 GMS LLM이 **1문장 짧은 코멘트** 생성 (토큰 최소화)
- 24시간 캐시로 동일 종목 반복 호출 차단

---

## 주요 기능

| 기능 | 설명 |
|:---|:---|
| **퀴즈 & 지식 그래프** | 600문항 고정 문제 은행 기반 진단, 정답률이 지식 그래프 노드 이해도로 실시간 반영 |
| **AI 처방전** | 자산 포트폴리오 + 지식 이해도 기반 개인 맞춤 금융 처방 리포트 |
| **커뮤니티** | 자산 분야별 게시판, 피드형 레이아웃, 인기글·추천글 사이드바, AI 댓글 필터 |
| **예금·적금 비교** | 금융감독원 데이터 기반 전국 은행 상품 금리 실시간 비교 |
| **ETF·주식 조회** | 국내외 종목 실시간 시세·차트, AI 코멘트, 관련 뉴스 |
| **주요 자산 시세** | 금·은·비트코인·이더리움·한국/미국 REIT ETF 차트 (Yahoo Finance) |
| **AI Buddy** | 자연어 명령 기반 금융 코칭 에이전트 + 반려 캐릭터 육성 시스템 |
| **자산 포트폴리오** | 부동산·예적금·주식·보험 등록, 거물 투자자 포트폴리오 비교 |
| **금융 유튜브** | 키워드 기반 교육 영상 검색, 기본 추천 4개 자동 표시 |
| **주변 은행 찾기** | Kakao Maps SDK 기반 현위치 주변 은행 지점 탐색 |

---

## 프로젝트 구조

```
13-pjt/
├── skeleton/                # Django 통합 백엔드
│   ├── accounts/            # 커스텀 유저 모델 · 인증
│   ├── assets/              # 자산 포트폴리오 관리
│   ├── buddy/               # AI Buddy · 뉴스 · 상점 · 보상
│   ├── chatbot/             # GMS 기반 자연어 에이전트
│   ├── commodity/           # 금·은·코인·REIT 시세
│   ├── community/           # 게시판 · 댓글 · 좋아요
│   ├── config/              # Django 설정 · URL 라우팅
│   ├── etf/                 # ETF·주식 조회 · AI 분석
│   ├── finlife/             # 금융상품 비교
│   ├── graph/               # 지식 그래프 · Mastery
│   ├── maps/                # 지도 API
│   ├── neuromap/            # 뉴로맵 시각화
│   ├── quiz/                # 퀴즈 문제 은행 · 이력
│   └── recommend/           # AI 처방전 · 포트폴리오
├── frontend/                # Vue 3 SPA
│   ├── src/
│   │   ├── views/           # 페이지 컴포넌트
│   │   ├── components/      # 공통 · 기능별 컴포넌트
│   │   ├── stores/          # Pinia 상태 관리
│   │   ├── api/             # axios API 클라이언트
│   │   ├── router/          # Vue Router 설정
│   │   └── assets/css/      # Tailwind CSS v4 · 전역 스타일
│   └── vite.config.ts       # Vite · Reverse Proxy 설정
├── DB/                      # ERD · DB 명세 문서
├── Design/                  # 디자인 산출물
└── Sprint Planning/         # 기획 · 스프린트 문서
```

---

## 퀴즈 진단 체계

퀴즈와 지식 그래프는 다음 분류 체계로 일관성 있게 구성됩니다.

| 대분류 (Asset) | 소분류 (Cognitive Type) | 레벨 |
|:---|:---|:---|
| 일반 · 증권 · 채권 | 경제이론 · 상황판단 | 1 ~ 5 (기초 → 심화) |
| 예금/적금 · 보험 | 지식 · 사고력 · 시사 | 1 ~ 5 |
| 부동산 · 기타 | 실무 · 규제 | 1 ~ 5 |

> 총 600문항 = 6개 자산 분야 × 5개 유형 × 5개 레벨 × 약 4문항

---

## 실행 방법

### Backend

```bash
cd skeleton
python -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # API 키 설정 후 사용
python manage.py migrate
python manage.py load_quiz_data # 퀴즈 600문항 적재
python manage.py runserver      # http://localhost:8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev    # http://localhost:5173 (Vite + Reverse Proxy 자동 구성)
```

> 프론트엔드 개발 서버 실행만으로 Django 백엔드 프록시가 자동 설정됩니다.  
> 브라우저에서 `http://localhost:5173` 하나만 열면 됩니다.

### 빌드 검증

```bash
cd frontend
npm run build   # vue-tsc 타입 체크 + Vite 번들링
```

### 환경변수 (`.env`)

```bash
# LLM
UPSTAGE_API_KEY=...
GMS_API_KEY=...
GMS_BASE_URL=https://gms.ssafy.io/gmsapi/api.openai.com/v1

# 외부 API
NAVER_CLIENT_ID=...
NAVER_CLIENT_SECRET=...
VITE_YOUTUBE_API_KEY=...       # frontend/.env
VITE_KAKAO_MAP_KEY=...         # frontend/.env

# DB (MySQL 전환 시)
DB_ENGINE=mysql
DB_NAME=ddokdi
DB_USER=ddokdi_user
DB_PASSWORD=...
DB_HOST=127.0.0.1
DB_PORT=3306
```
