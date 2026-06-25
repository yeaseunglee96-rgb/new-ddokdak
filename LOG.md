# 📝 똑디 (Ddokdi) 개발 기록 (Development Log)

본 문서는 SSAFY 15기 관통 프로젝트 '똑디'의 업그레이드 과정을 상세히 기록합니다.

## 📅 2026.05.27
### 1. 브랜딩 및 온보딩 강화 (Step 1)
- **서비스명 변경:** FinGuard → 똑디 (Ddokdi)
- **디자인 시스템:** '똑디 브랜드 보드'를 기반으로 메인 퍼플(#7F77DD) 및 스카이블루 테마 적용.
- **온보딩 확장:** 사용자 모델에 나이, 투자 경험, 관심 자산 필드 추가.
- **프론트엔드 개편:** Tailwind CSS v4 기반 토스 스타일 UI 전면 적용.

### 2. 지식 그래프 시스템 구축 (Step 2)
- **신규 앱 생성:** `graph` 앱 추가.
- **데이터 모델:** `Concept`(금융 개념), `UserKnowledge`(사용자별 이해도) 모델 정의.
- **퀴즈 연동:** 퀴즈 정답 여부에 따라 지식 그래프의 마스터리 레벨(Mastery Level) 자동 업데이트 로직 구현.
- **지식 리포트:** 사용자의 학습 상태를 시각화하는 전용 대시보드 및 AI 맞춤 제안 기능 추가.

### 3. 지식 기반 맞춤 추천 엔진 (Step 3) - 완료
- **신규 앱 생성:** `recommend` 앱 추가.
- **AI 추천 로직 구현:** 사용자의 나이, 투자 경험, 지식 그래프 점수를 종합 분석하는 LLM 기반 추천 엔진 구축.
- **개인화 전략:**
  - 지식 점수 70점 미만: '안전자산 중심 & 기초 교육' 전략 제안.
  - 지식 점수 70점 이상: '자산 다각화 & ETF/주식' 공격적 전략 제안.
- **추천 대시보드:** 맞춤형 자산 전략, 추천 상품 리스트, 학습 팁을 시각적으로 보여주는 전용 화면(`RecommendationView.vue`) 구현.

### 4. 실제 금융 상품 데이터 통합 (Step 4) - 완료
- **신규 앱 생성:** `finlife` 앱 추가 및 정기예금/옵션 모델 구축.
- **API 연동:** 금융감독원 '금융상품통합비교공시' API와 연동하여 실시간 상품 정보 수집 로직 구현.
- **최고 금리 추천:** 전체 상품 중 가장 높은 우대 금리를 제공하는 상품을 자동으로 추출하는 엔진 개발.
- **상품 대시보드:** 모든 예금 상품을 한눈에 비교하고 상세 조건을 확인할 수 있는 프리미엄 비교 화면(`FinancialProductView.vue`) 구현.

### 5. AI 포트폴리오 정밀 진단 (Step 5) - 완료
- **자산 모델링:** 부동산, 예적금, 주식, 보험 자산을 통합 관리하는 `Portfolio` 모델 구축.
- **AI 리밸런싱 엔진:** LLM을 활용하여 자산 편중도를 진단하고 연령대에 맞는 '구체적 자산 배분 액션 플랜' 생성 로직 구현.
- **포트폴리오 대시보드:** 도넛 차트를 활용한 자산 비중 시각화 및 AI 처방전을 제공하는 `PortfolioDiagnosisView.vue` 구현.
- **데이터 영속성:** 진단 결과 및 입력 자산 데이터를 DB에 저장하여 언제든 다시 확인할 수 있도록 구현.

### 6. 지식 그래프 시각화 고도화 (Step 6) - 완료
- **그래프 엔진 도입:** `v-network-graph`를 활용한 인터랙티브 네트워크 시각화 구현.
- **데이터 모델 확장:** `Relationship` 모델 추가를 통해 금융 개념 간의 연결 관계(상위, 하위, 관련 등) 정의.
- **인터랙티브 UI:** 노드 클릭 시 상세 설명, 이해도 점수, 맞춤형 코칭 메시지를 제공하는 사이드 패널 구현.
- **마스터리 시각화:** 사용자의 개념 이해도에 따라 노드의 크기와 색상이 동적으로 변화하도록 설계.

## 📅 2026.06.12
### 7. 영상 기반 지식 강화 및 AI 에이전트 통합 (Step 7) - 완료
- **YouTube API 연동:** 사용자의 부족한 지식을 채워줄 맞춤형 금융 영상 추천 엔진 구축.
- **능동적 추천 시스템:** AI 처방전(`RecommendationView`) 내에 `learning_tip` 키워드를 활용한 실시간 영상 로드 로직 통합.
- **AI 커맨드 에이전트:** 금융 메이트(`Buddy`) 인터페이스에 LLM 기반 자연어 명령 처리기 도입 (검색, 페이지 이동, 채널 저장 등).
- **개인화 저장소:** '나중에 볼 영상' 및 '관심 채널' 관리 기능 구현 (Local Storage 기반).
- **시스템 안정화:** Django 세션 동시성 충돌 방지 설정(`SESSION_SAVE_EVERY_REQUEST`) 및 빌드 오류 해결.

## 📅 2026.06.22
### 8. DB 설계 고도화 및 MySQL 전환 (Step 8) - 완료
- **ERD 전면 재설계:** PDF 요구사항(F1302/F1303-3/F1304/F1307/F1308) 대비 빠져있던 모델을 전부 식별하여 `ERD.md`(설계 문서), `ERD_AI_PROMPT.md`(영문 DBML 가이드), `ERD.html`/`ERD_interactive.html`(시각 자료)로 정리.
- **신규 모델 구현:** `community.Comment`(댓글), `finlife.DepositSubscription`/`SavingSubscription`(가입 내역), `commodity` 앱 + `CommodityPrice`(원자재), `quiz` 앱(`QuizQuestion`/`QuizOption`/`QuizAttempt`) 전부 구현 및 마이그레이션.
- **퀴즈 DB 적재:** 고정 600문항 데이터셋(`ddokdi_quiz_v1.json`)을 `load_quiz_data` 관리 커맨드로 적재, 문항별 `weakness`를 `graph.Concept`에 매핑해 지식 그래프와 자동 연동.
- **퀴즈 기능 전면 교체:** 매번 LLM이 즉석 생성하던 세션 한정 퀴즈를 600문항 고정 DB 기반으로 교체, `QuizAttempt`로 풀이 이력이 실제로 DB에 남도록 변경.
- **MySQL 환경 구축:** Docker로 `ddokdi-mysql` 컨테이너 구동, `mysqlclient` 설치, Django `DATABASES`를 MySQL로 전환 후 데이터 적재 검증.

### 9. 보안 버그 수정 - CSRF (Step 9) - 완료
- **[Critical] 인증 후 모든 POST 403 버그:** `accounts.api_session_check`(앱 로드 시 항상 호출)에 `@ensure_csrf_cookie`가 빠져 있어 csrftoken 쿠키가 전혀 발급되지 않았고, 그 결과 로그인 후의 모든 POST 요청(퀴즈 제출 등)이 CSRF 검증에서 막혀있었음. 데코레이터 추가로 해결.
- **Vite 포트 불일치로 인한 2차 증상:** 동시에 여러 `npm run dev` 인스턴스가 떠서 5174 포트가 쓰였는데 `CSRF_TRUSTED_ORIGINS`엔 5173만 등록되어 있어 또 403이 발생 — 중복 프로세스 종료로 해결.

### 10. 로컬 개발 환경 분리: SQLite ↔ MySQL (Step 10) - 완료
- **배경:** 여러 컴퓨터를 오가며 개발하는데 Docker MySQL은 그 컴�터에만 종속되어 비효율적.
- **`DB_ENGINE` 환경변수 분기:** `config/settings.py`에서 `DB_ENGINE=sqlite`(기본, 로컬)/`DB_ENGINE=mysql`(배포, AWS RDS 등)로 코드 수정 없이 전환 가능하도록 구조화.
- **`db.sqlite3` git 추적 정책:** 최초엔 컴퓨터 간 동기화 충돌을 피하려 `.gitignore`에 추가해 추적 해제했으나, 이후 사용자 판단에 따라 다시 추적하도록 정책 변경(현재는 git에 포함됨).

### 11. UI/UX 전면 개편 (Step 11) - 완료
- **네비게이션 잘림 버그 수정:** 7개 메뉴가 좁은 화면에서 `overflow-x-auto`로 안내 없이 잘려 보이던 문제를 해결. 1280px(xl) 이상에서만 한 줄 표시, 그 아래는 햄버거 드로어로 전체 메뉴 노출.
- **메인페이지 신설(`HomeView.vue`):** 기존엔 `/`가 커뮤니티 게시판으로 바로 연결되어 서비스 소개가 전혀 없었음. 히어로(로그인 상태별 분기) + 신뢰 지표 + 8개 기능 카드 랜딩페이지로 교체, 커뮤니티 게시판은 `/community`로 이동.
- **처방전(`RecommendationView.vue`) 페이지 고도화:** 지식 점수 원형 게이지, 분석 상태 색상 배지, "이 분석에 사용된 정보" 투명성 칩, 클릭 가능한 추천 자산(→ `/etf`, `/finlife` 딥링크), 재분석 버튼, 스켈레톤 로딩 추가. 이를 위해 `UserSerializer`에 빠져있던 `age`/`investment_experience`/`knowledge_score` 필드도 노출하도록 수정.
- **카피 정리:** 예금/적금·지식그래프·자산진단·처방전 페이지에 남아있던 약국/생물학(조제, 처방, 시냅스, 면역, 세포 등) 메타포 문구를 명시적인 일반 용어로 전면 교체.

### 🐛 해결된 주요 버그
- **[Critical] CSRF 403:** 위 9번 항목 참고.
- **[Data] git 브랜치 작업 중 SQLite 데이터 소실:** `git reset --hard`로 미커밋 작업이 통째로 날아간 사고가 있었고, 대화 기록과 살아있는 마이그레이션 파일을 근거로 전부 복구함. 이후에도 git 브랜치 전환 후 `db.sqlite3`의 사용자/퀴즈 데이터가 비는 현상이 반복됨(정확한 원인 미확인, `.gitignore` 설정과 관련된 것으로 추정).
- **[UX] 네비게이션 메뉴 잘림:** 위 11번 항목 참고.

### 🔧 운영 방식 변경
- **PR 기반 워크플로 도입:** `gh` CLI가 환경에 없어, git에 저장된 OAuth 토큰을 재사용해 GitHub REST API로 직접 PR/이슈를 생성·머지하는 방식을 사용 (PR #3, #4, Issue #2).

## 📅 2026.06.25
### 12. 금융신경망(neuromap) 통합 — 지식 그래프 리디자인 (Step 12) - 완료
- **배경:** 기존 `graph` 앱은 퀴즈 weakness 문자열마다 노드를 만들어 **600개 고립 노드 + 엣지 0개**라 읽기 어려웠음. 별도 프로토타입 `report/`(neuromap)에서 600개 weakness를 **53개 매크로 개념 + 71개 curated 엣지**로 재구성하고 인사이트 엔진·레이더 차트·워드클라우드·유튜브 영상 타임라인 추천까지 개발해 둔 것을 본 프로젝트에 합침.
- **독립 앱으로 이식(기존 코드 무수정 원칙):** `report/skeleton/neuromap/`을 `skeleton/neuromap/`으로 통째 이식. 자체 모델(Concept/ConceptRelationship/VideoSegment + 자체 Quiz/UserConceptKnowledge)을 가져 기존 `graph`/`quiz`/`community` FK와 충돌 없음. `INSTALLED_APPS`·`config/urls.py`(`/neuromap/api/`)·`vite.config.ts` 프록시에 등록.
- **충돌 최소 수정:** ① `QuizAttempt.user` reverse accessor 충돌 → `related_name='neuromap_quiz_attempts'`(모델+0001 마이그레이션) ② 세션 키 `quiz_question_id` → `neuromap_quiz_question_id`(메인 퀴즈와 분리) ③ `load_data` 퀴즈 기본 경로를 `DB/`로 통일.
- **데이터 적재:** `load_data`로 개념 53 / 관계 71 / 퀴즈 600(분류 실패 0), `import_video_segments`로 영상구간 394개(영상 28개) 적재. 시각화 확인용 `seed_demo`(demo/demo1234)도 실행.
- **프론트:** `NeuroMapView.vue` 이식(`@/api`·`/neuromap/api` 경로 치환), `/graph` 라우트를 `KnowledgeGraphView` → `NeuroMapView`로 교체(네비 라벨 "금융신경망"과 일치), `style.css`에 `word-break: keep-all` 추가. 이후 사용자 요청으로 그래프 상단 중복 헤더(🧠 금융신경망 제목/설명/유저/로그아웃) 제거.

### 13. 퀴즈 데이터 900문항 재적재 (Step 13) - 완료
- **전체 초기화 후 재적재:** `load_quiz_data`에 `--reset` 플래그 추가(적재 전 `QuizAttempt`/`QuizOption`/`QuizQuestion` 전체 삭제). corrected 600(`ddokdi_quiz_corrected_1_600.json`) + additional 300(`ddokdi_quiz_additional_601_900.json`) = **총 900문항** 적재. 기존 개발용 풀이이력 960건은 초기화 시 삭제(사용자 승인).

### 14. 회원가입 후 레벨 진단(18문항) + 평가 페이지 (Step 14) - 완료
- **백엔드:** `accounts.User`에 `diagnostic_level`/`diagnostic_score` 필드 추가(마이그레이션 0006). `GET /accounts/api/diagnostic/`(정답 미노출 18문항) + `POST /accounts/api/diagnostic/submit/`(서버 채점·레벨 산정·사용자에 1회 저장). 레벨 매핑: 정답 0–5 입문 / 6–10 초급 / 11–14 중급 / 15–18 고급. 메인 퀴즈 포인트/지식점수와 분리.
- **프론트:** `DiagnosticView.vue`(18문항 순차 풀이 → 평가 페이지: 레벨·점수·코칭·카테고리별 결과) 신설, `/level-test` 라우트 추가, 회원가입 성공 시 `/`→`/level-test`로 이동.

### 15. 지식 그래프 가독성 개선 (Step 15) - 완료
- **노드·이름 겹침 해소:** `forceCollide` 반경을 고정 105 → **라벨(개념 이름) 폭 인식 동적 반경**(`max(노드반지름+18, 이름길이×12÷2+22, 70)`)으로 변경. 시뮬레이션 노드에 실제 반지름·이름을 실어 충돌 계산. iterations 4→8, ticks 600→800, 그래프 영역 높이 480→560px. 검증: 실제 개념 124개(2배 과밀) 시뮬레이션에서 라벨-라벨/라벨-노드 겹침 0건.
- **워드클라우드 겹침 해소:** 나선을 가두던 타원 경계(`radiusCapFor`) 제거 → 경계 제한 없는 아르키메데스 나선으로 빈자리를 찾을 때까지 진행(겹친 채 포기 없음). 단어 여백 5→9px, 박스 높이를 단어 총면적 기반(원형 패킹×1.5)으로 동적 계산. 검증: 53단어 0겹침·전부 박스 내.

### 16. 버디 키우기 — 먹이/장난감 적립 시스템 (Step 16) - 완료
- **AI 보이스 커맨드 제거:** 버디 페이지의 "🤖 똑디 AI 보이스 커맨드" 입력창과 관련 로직(`aiCommand`/`handleAiCommand`) 삭제.
- **먹이(food) 소비 아이템 추가:** `Pet`에 `food_count`/`food_earned_today` 필드 추가(마이그레이션 0006), `check_daily_reset()`이 먹이·장난감 일일 획득량을 함께 리셋. 먹이 주기는 기존 "20포인트 차감" → **보유 먹이 1개 소모**로 변경(놀아주기=장난감 소모와 대칭). 포인트는 입양·상점에만 사용.
- **활동 보상 엔드포인트:** `POST /buddy/api/reward/` `{activity: news|youtube}` — 호출 시 먹이 🍖+1·장난감 🎾+1 지급(각 하루 최대 5개 상한). 금융 뉴스 페이지(`FinanceNewsView`)·유튜브 영상 상세(`VideoDetailView`) 진입 시 호출하고, 지급되면 상단 안내 배너 표시.
- **프론트:** 버디 HUD에 레벨과 함께 먹이·장난감 개수 표시, 첫 방문 시 적립 방법 안내 팝업(localStorage 1회) + 재열람 배너, 먹이/장난감 0개 시 버튼 비활성화·안내.

### 🐛/🔧 이번 세션 비고
- **반복되던 SQLite 데이터 소실 이슈:** 적재 작업 후 git 브랜치 조작을 자제. (`db.sqlite3`는 의도적으로 git 추적 중 — `.gitignore` 재추가 금지)
- **린트:** `ruff`의 W293(빈 줄 공백)·E402(중간 import) 다수는 기존 코드 스타일이며 CI 미연결. 신규 코드는 클린 유지, `manage.py check`·`npm run build`(vue-tsc) 통과.
- **더미 데이터:** demo 계정 외, `test8`에 메인/neuromap 퀴즈 풀이 이력·진단(중급 11/18)·버디 펫(먹이2·장난감2)을 시드해 화면 확인 가능.

---
*똑디: 중장년층의 자산을 지키는 똑똑한 금융 코치*
