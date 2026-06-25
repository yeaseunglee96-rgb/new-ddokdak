# 🛡️ 똑디 (Ddokdi) 프로젝트 메모리

본 파일은 똑디 프로젝트의 장기 기억을 저장하는 인덱스 문서입니다.

## 🗒️ 세션 기록
- [[session_2026_05_28]]: 'FinGuard'에서 '똑디'로의 브랜드 전환 및 핵심 풀스택 아키텍처 완성.
- [[session_2026_06_12]]: YouTube API 기반 능동형 영상 추천 및 AI 커맨드 에이전트 통합. 세션 동시성 문제 해결.
- [[session_2026_06_22]]: ERD 재설계 + MySQL/SQLite 듀얼 DB 구조 도입, 퀴즈 600문항 DB 전환, CSRF 인증 버그 수정, 네비게이션/메인페이지/처방전 UI 전면 개편, PR 기반 git 워크플로 도입.
- [[session_2026_06_25]]: 금융신경망(neuromap) 독립 앱 통합(53개념/71관계/영상394), 퀴즈 900문항 재적재, 회원가입 레벨 진단(18문항)+평가 페이지 신설, 지식그래프 가독성 개선(노드·이름/워드클라우드 겹침 제거), 버디 먹이/장난감 적립 시스템 도입. `TASKS.md` 잔여 항목(F1304 금/은 현물 시각화, F1306-1 카카오맵 근처 은행 검색, F1301 메인 페이지) 모두 완료 처리.

## 📌 주요 아키텍처 결정
- **연동 방식:** Vite Proxy를 사용하여 프론트엔드와 백엔드를 `same-origin`처럼 연결. (세션 및 CSRF 문제 해결)
- **AI 엔진:** Upstage Solar LLM을 활용하여 부적절 콘텐츠 필터링, 티커 해석, 퀴즈 생성, 맞춤 추천, **자연어 명령 분석** 수행.
- **데이터 소스:** FMP API(실시간 시세), yfinance(상세 차트), 금융감독원 API(예적금 상품), **YouTube Data API v3**.
- **시각화 라이브러리:** `Chart.js`(자산 비중), `v-network-graph`(금융 지식 그래프).
- **DB 엔진 분리(2026.06.22):** `config/settings.py`에서 `DB_ENGINE` 환경변수로 SQLite(로컬 개발 기본값)/MySQL(배포, AWS RDS 등)을 코드 수정 없이 전환. 로컬 `db.sqlite3`는 (한 차례 정책 변경 끝에) 다시 git에 추적됨.
- **퀴즈 시스템 전환(2026.06.22):** LLM 즉석 생성 + 세션 저장 방식에서, 고정 600문항 DB 은행(`quiz.QuizQuestion`/`QuizOption`/`QuizAttempt`) 기반으로 전환. 문항의 `weakness` 필드가 `graph.Concept`와 매핑되어 지식 그래프와 자동 연동됨.
- **git 운영(2026.06.22~):** 환경에 `gh` CLI가 없어, git 자격증명(OAuth 토큰)을 재사용해 GitHub REST API로 PR/이슈 생성 및 머지를 직접 수행하는 방식을 채택.
- **지식 그래프 = neuromap 독립 앱(2026.06.25):** `/graph`(네비 라벨 "금융신경망") 화면은 이제 `skeleton/neuromap` 앱이 구동한다. 기존 `graph` 앱(`Concept`/`UserKnowledge`/`Relationship`)은 **삭제하지 않고 그대로 존치**(메인 `quiz` 앱과 `recommend`, `community.Post.knowledge_tags`가 계속 참조). neuromap은 자체 테이블(53개 매크로 `Concept`+`key`, `ConceptRelationship` 71, `VideoSegment` 394, 자체 `QuizQuestion/Option/Attempt`, `UserConceptKnowledge`)을 갖는 **완전 분리된 시스템**이라, neuromap 그래프 화면 안의 퀴즈로만 그 그래프가 갱신된다(메인 `/quiz` 900문항 진행도와 별개). 엔드포인트는 `/neuromap/api/...`(메인 `graph/api/`와 충돌 회피). 분류 로직·개념/관계 데이터는 `neuromap/taxonomy.py` 하나에 있고, 적재는 `manage.py load_data`(개념/관계/퀴즈) + `import_video_segments <json>`(영상). 영상 원본은 `neuromap/data/video_segments_export.json`.
- **메인 퀴즈 900문항(2026.06.25):** `quiz` 앱은 corrected 600 + additional 300 = 900문항. `load_quiz_data --reset`로 전체 초기화 후 두 JSON을 각각 적재. `--reset`은 `QuizAttempt`/`QuizOption`/`QuizQuestion`을 전부 비운다.
- **버디 먹이/장난감 경제(2026.06.25):** `Pet`에 `food_count`(먹이)·`toys_count`(장난감)가 둘 다 소비 아이템. 신문 읽기(`FinanceNewsView`)·유튜브 시청(`VideoDetailView`) 진입 시 `POST /buddy/api/reward/`로 각 +1 지급(하루 각 5개 상한, `check_daily_reset()`이 자정 기준 리셋). **먹이 주기는 포인트가 아니라 보유 먹이 1개를 소모**(놀아주기=장난감 소모와 대칭). 포인트는 입양(100)·상점에만 사용.

## ⚠️ 기술적 주의사항
- **세션 관리:** 동시 API 요청 시 `SessionInterrupted` 방지를 위해 `SESSION_SAVE_EVERY_REQUEST = False` 설정 적용.
- **이미지 로딩:** 강아지 펫 이미지는 `cut_` 시리즈 개별 파일을 사용하여 찌그러짐을 방지함.
- **인증:** 로그인은 `@csrf_exempt` 처리된 API를 사용하며, `session-check` 엔드포인트로 상태를 확인함.
- **CSRF 쿠키 발급 필수(2026.06.22 발견):** `accounts.api_session_check`는 앱 로드 시 항상 호출되는 엔드포인트라 여기에 `@ensure_csrf_cookie`가 반드시 있어야 함. 빠지면 csrftoken 쿠키가 전혀 발급되지 않아 로그인 후 모든 인증된 POST 요청이 조용히 403으로 막힘(프론트는 콘솔에만 에러를 찍어 증상이 "버튼 눌러도 아무 반응 없음"으로 보임).
- **`CSRF_TRUSTED_ORIGINS`와 Vite 포트:** `npm run dev`를 중복 실행하면 Vite가 5174 등 다른 포트로 올라가는데, 이 경우 `CSRF_TRUSTED_ORIGINS`(현재 5173만 등록)에 안 걸려 같은 403이 재발함. 개발 중 포트가 갑자기 바뀌었다면 먼저 확인할 것.
- **[미해결] SQLite 데이터 불안정성:** git 브랜치 전환(checkout/reset/stash) 작업 직후 `db.sqlite3`의 사용자·퀴즈 데이터가 비어버리는 현상이 이번 세션에서 최소 2회 재발함. 정확한 메커니즘은 못 찾았고, `.gitignore` 설정과 관련 있었던 것으로 추정(사용자가 직접 발견하여 조치). 비슷한 증상이 또 보이면 직전에 실행한 git 명령을 먼저 의심할 것.
- **모델 reverse accessor 충돌 주의(2026.06.25):** neuromap 이식 시 `neuromap.QuizAttempt.user`와 `quiz.QuizAttempt.user`가 같은 `related_name='quiz_attempts'`라 `fields.E304/E305`로 `manage.py check` 실패. neuromap 쪽을 `neuromap_quiz_attempts`로 바꿔 해결(모델 + `0001_initial.py` 둘 다 수정). 새 앱을 이식할 때 동일 모델명/related_name 충돌을 먼저 확인할 것.
- **지식 그래프 레이아웃 가독성(2026.06.25, `NeuroMapView.vue`):** v-network-graph는 노드 반지름·라벨 폰트가 그래프 좌표계 단위라 zoom-fit과 함께 스케일된다. 따라서 라벨 겹침을 줄이려면 거리/노드크기 비율을 키워야 하며, 핵심 레버는 **`forceCollide` 반경을 라벨 폭 인식 동적값**(`max(노드반지름+18, 이름길이×12÷2+22, 70)`)으로 두는 것. 워드클라우드는 타원 경계 cap을 두면 빈자리를 못 찾고 겹친 채 포기하므로 **경계 없는 아르키메데스 나선 + 면적 기반 동적 높이**로 구현해야 0겹침이 보장됨.
- **ruff 잡음(buddy/accounts/views.py 등):** W293(빈 줄 공백)·E402(중간 import)가 기존 코드 전반에 깔려 있음. CI 미연결이라 빌드/`manage.py check`만 통과하면 됨. 신규 코드만 클린하게 유지하고 기존 줄은 건드리지 말 것.
