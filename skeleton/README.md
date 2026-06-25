# 똑닥 백엔드 (Django API)

똑닥(Ddokdak)의 통합 백엔드입니다. Django REST Framework 기반으로 회원, 커뮤니티, 금융 퀴즈, 지식 그래프, 금융상품, ETF/주식, Buddy AI, 자산 관리, 추천 API를 제공합니다.

---

## 기술 스택

- **Framework**: Django 5.2
- **API**: Django REST Framework
- **Database**: SQLite3 (개발 환경)
- **AI/LLM**: OpenAI, Upstage/Solar 연동 구조, Google GenAI OCR
- **Financial Data**: yfinance, 금융상품 데이터, 뉴스/외부 API 수집
- **Utilities**: pandas, requests, beautifulsoup4, python-dotenv, django-cors-headers

---

## 주요 앱

| 앱 | 역할 |
| :--- | :--- |
| `accounts` | 회원가입, 로그인, 사용자 프로필 |
| `community` | 관심 자산별 게시판, 게시글, 댓글, 데이터 카드 |
| `quiz` | 금융 퀴즈와 학습 점수 관리 |
| `graph` | 지식 그래프와 Mastery 데이터 |
| `portfolio` | 포트폴리오 데이터 |
| `recommend` | 자산 진단과 맞춤형 추천 |
| `assets` | 자산 등록, 대시보드, 이미지 업로드/OCR 보조 |
| `etf` | ETF/주식 가격 조회와 AI 분석 |
| `finlife` | 예금/적금 금융상품 비교 |
| `commodity` | 원자재 가격 데이터 |
| `maps` | 주변 은행/지도 API |
| `buddy` | AI 금융 메이트, 뉴스, 포인트/상점 |

---

## API 라우팅

```text
/admin/
/accounts/
/community/
/quiz/
/portfolio/
/etf/
/buddy/
/graph/
/recommend/
/finlife/
/commodity/
/maps/
/assets/api/
```

루트 경로(`/`)는 커뮤니티 API로 리다이렉트됩니다.

---

## 환경 변수

`.env.example`을 참고해 `.env`를 구성합니다.

주요 항목:
- Django `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`
- CORS/프론트엔드 도메인
- OpenAI 또는 Upstage 계열 LLM API 키
- Google GenAI/OCR 관련 키
- 금융상품, 지도, 뉴스 등 외부 API 키

실제 키가 들어간 `.env`는 커밋하지 않습니다.

---

## 실행 방법

```powershell
cd skeleton
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

기본 주소: `http://localhost:8000`

---

## 점검 명령

```powershell
python manage.py check
python manage.py test
```

금융상품 데이터 갱신 명령이 필요한 경우 관리 커맨드를 사용합니다.

```powershell
python manage.py update_finlife
```

---

## 프론트엔드 연동

통합 Vue 앱은 `../frontend`에 있습니다. 백엔드를 `8000` 포트에서 실행한 뒤 프론트엔드를 실행합니다.

```powershell
cd ..\frontend
npm install
npm run dev
```
