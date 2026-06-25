# 금융신경망 — 지식 그래프 리디자인 (독립 기능 프로토타입)

메인 프로젝트(`13-pjt`, 똑디)의 지식 그래프 기능을 따로 떼어내 개발하는 프로토타입입니다.
**메인 프로젝트 코드는 읽기만 했고 수정하지 않았습니다.** 데이터(퀴즈 600문항 JSON)만
한 번 복사해 `skeleton/data/`에 두고 사용합니다.

## 문제

메인 프로젝트의 `graph.Concept`는 퀴즈 문항의 `vulnerability_analysis.weakness` 문자열을
그대로 노드로 만듭니다. weakness는 600문항이 전부 고유값이라 **노드가 최대 600개** 생기고,
`graph.Relationship`을 채우는 시드 로직이 어디에도 없어서 **엣지가 0개**입니다. 즉 지금의
"지식 그래프"는 사실상 600개의 고립된 점입니다 — 한눈에 읽을 수 없는 게 당연합니다.

## 해결 방향

600개의 세부 weakness를 의미 기반으로 재그룹화해서, 사람이 한 화면에서 읽을 수 있는
**53개의 매크로 개념**으로 묶고, 그 사이에 **71개의 curated 관계(엣지)**를 직접 설계해
연결했습니다. 핵심은 퀴즈의 6개 카테고리(일반/증권/채권/예금적금/보험/부동산)에 얽매이지
않은 것입니다 — "예금자보호", "금리-채권가격 역관계" 같은 개념은 여러 카테고리에 중복으로
등장하는데, 이걸 카테고리별로 쪼개면 같은 개념이 여러 노드로 나뉘어 오히려 더 헷갈립니다.
대신 노드 색상은 9개 도메인(거시경제/예적금/세금연금/증권/채권/보험/부동산/투자심리/
안전소비자보호)으로 별도 표시해 분야 구분과 개념 단위 분류를 분리했습니다.

분류 로직과 전체 데이터는 `skeleton/neuromap/taxonomy.py` 하나에 있습니다:
- `CONCEPTS`: 53개 매크로 개념 (key, 이름, 도메인, 설명)
- `RELATIONSHIPS`: 71개 curated edge (선행개념/연관개념)
- `classify_weakness()`: weakness 원문 → 매크로 개념 key (키워드 규칙, 600개 전부 커버, unmatched 0)

검증 결과: 53개 노드 전체가 하나의 연결된 그래프를 이루고(고립 노드 0개), 600개 weakness가
전부 분류됩니다 (`load_data` 실행 로그에서 확인 가능).

## 인사이트 엔진

단순히 "이해도 낮은 순" 정렬이 아니라, 그래프 구조를 활용한 3가지 인사이트를 계산합니다
(`neuromap/views.py`의 `_compute_insights`):

1. **가장 취약한 영역**: 시도 횟수가 3회 이상인 개념 중 이해도가 가장 낮은 것.
   (라플라스 스무딩 적용 — 1번 찍어서 틀린 노드가 "가장 취약"으로 잘못 뽑히는 것을 방지)
2. **허브 개념**: 학습은 했지만 약한(이해도 50% 미만) 개념 중, 그래프에서 연결이 가장 많은 것.
   "이걸 보완하면 주변 영역까지 한번에 좋아진다"는 메시지로 노출됩니다.
3. **다음 학습 추천**: 아직 안 배운 개념 중, 이미 잘 아는(이해도 60% 이상) 이웃 개념을
   가장 많이 가진 것 — 그래프의 prerequisite 엣지를 따라가는 추천입니다.

## 구조

```
skeleton/   Django REST 백엔드 (메인 프로젝트와 동일한 구조: Concept/Relationship/Quiz 모델)
  neuromap/        지식 그래프 + 퀴즈 앱 (메인의 graph + quiz 앱을 합친 슬라이스)
    taxonomy.py    53개 개념 + 71개 관계 + 분류 규칙 (이 프로젝트의 핵심 데이터)
    models.py      Concept, ConceptRelationship, QuizQuestion/Option/Attempt, UserConceptKnowledge
    views.py       api_graph(그래프+인사이트), api_concept_history, api_quiz_question, api_quiz_answer
    urls.py        /graph/api/, /graph/api/concept/history/, /graph/api/quiz/question/, /graph/api/quiz/answer/
    management/commands/
      load_data.py   개념/관계 시드 + 퀴즈 600문항 적재 (메인 프로젝트 JSON 복사본 사용)
      seed_demo.py   데모 유저(demo/demo1234) + 가상 풀이기록 생성 (시각화 확인용)
      fetch_video_segments.py    유튜브 재생목록 자막 → VideoSegment 적재 (--export-json 옵션 있음)
      import_video_segments.py   다른 컴퓨터에서 만든 JSON 결과를 VideoSegment로 적재
      relabel_video_segments.py  기존 VideoSegment.text로 label만 재계산 (유튜브 재호출 불필요)
  accounts/        최소 session 로그인/회원가입 (메인의 accounts.api_session_check 패턴과 동일)
frontend/   Vue 3 + TS, v-network-graph + d3-force + chart.js(Radar) (메인의 KnowledgeGraphView.vue와 같은 스택 + 차트 추가)
  src/NeuroMapView.vue   화면 전체 (그래프 + 인사이트 카드 + 레이더 차트 + 워드클라우드 + 상세 모달 + 영상 타임라인 + 퀴즈 모달)
standalone_fetch_video_segments.py   Django 없이 단독 실행되는 자막 추출 스크립트 (아래 "영상 타임라인" 절 참고)
```

## UI 기능 (1차 구현 이후 추가된 것들)

최초 README 작성 이후 사용자 피드백을 받아 다음을 추가했습니다. 메인에 합칠 때 "그래프만
있으면 된다"고 생각하고 넘어가기 쉬운 부분이라 따로 기록합니다.

- **인사이트 카드**: 전체 이해도 뱃지 + 분야별 이해도 레이더 차트(Chart.js) + 메시지 3종
  (가장 취약한 영역/허브 개념/다음 추천). 메시지는 백엔드가 `{kind, text}` 구조로 내려주고
  프론트가 `kind`별로 아이콘·배경색을 입힌다 (`INSIGHT_META` in `NeuroMapView.vue`).
- **그래프 엣지 스타일**: 같은 도메인끼리는 실선, 도메인이 다르면 점선(`dasharray`), 색은
  source 노드의 도메인 색, 밝기(opacity)는 두 끝 노드의 평균 이해도로 계산 (`edgeColor`,
  `edgeDasharray` in `NeuroMapView.vue`). 노드 자체는 `override-node` 슬롯으로 커스텀 SVG를
  그려서 이해도 %(또는 잠금 상태는 `?`)를 원 안에 표시한다 — 이모지(🔒)는 SVG `<text>`에서
  깨져서 렌더링되므로 쓰지 않았다.
- **상세 모달 + 실제 풀이 기록**: 노드를 클릭하면 팝업 모달이 뜨고, `api_concept_history`로
  DB(`QuizAttempt`)에서 이 사용자가 그 매크로 개념 아래 실제로 풀었던 문항들의 세부
  weakness/정답 여부를 가져와 보여준다 (집계 숫자 1개가 아니라 "왜 그 숫자가 나왔는지").
- **워드클라우드**: 이해도가 높을수록 글자가 크고 중심에, 낮을수록 작고 바깥에 배치된다.
  골든앵글 나선 + 충돌 시 아르키메데스 나선으로 빈 자리를 찾는 방식(d3-cloud와 유사)으로
  직접 구현했고, 실제 `<button>`의 `offsetWidth/Height`를 측정해 배치 — canvas
  `measureText`로 폭을 "추정"하면 실제 렌더링과 어긋나 단어가 겹치는 문제가 있었다.
  좁은 화면에서는 이해도가 높은 단어부터 일부만 보여주고(`wordCloudVisibleCount`), 너비/높이
  변화에 따라 `window resize` 이벤트로 그래프(`fitToContents`)와 워드클라우드를 함께
  재배치한다.
- **전역 CSS**: `style.css`의 `body`에 `word-break: keep-all`을 걸어서 한글이 음절 단위로
  끊겨 보이는 문제를 막았다. 메인 프론트에도 이 한 줄이 없다면 같이 옮기는 게 좋다.

## 영상 타임라인 추천 기능 (2차 추가)

사용자가 취약한 매크로 개념을 클릭하면, 지정한 유튜브 재생목록 2개의 영상에서 그 개념을
설명하는 구간을 찾아 그 타임라인부터 바로 재생해주는 기능입니다.

```
재생목록 영상 자막(youtube-transcript-api) → 45초 구간으로 청크 → 키워드 매칭
(taxonomy.classify_script_chunk) → VideoSegment(개념, video_id, start/end, label) →
프론트가 점수 높은 상위 5개를 보여주고, 클릭하면 그 구간만 iframe으로 재생
```

### 새로 추가된 것

- **`neuromap/taxonomy.py`**: `classify_script_chunk(text, min_score=2)` 추가.
  `classify_weakness()`(퀴즈 weakness용, "첫 매치 우선")와 달리 자막은 구어체로 길고 한
  구간에 여러 개념 키워드가 섞이므로, 점수 기반(`_RULES` 매치 가중치 2, 개념 이름 토큰
  매치 가중치 1)으로 가장 관련 있는 개념 하나를 고른다. `_GENERIC_NAME_TOKENS`로 "금융",
  "보호"처럼 너무 흔한 개념 이름 토큰은 매칭에서 제외하고, `_compact()`로 공백을 무시하고
  비교한다(자동 자막이 "보이스 피싱"처럼 띄어 쓰는 경우가 많아서).
  - **라벨(`label`)은 매치된 키워드가 아니라 `_extract_highlight()`로 그 구간 자막
    자체에서 뽑는다.** 처음엔 "매치된 키워드 중 가장 긴 것"을 라벨로 썼는데, `_RULES`
    키워드가 하나뿐인 개념(예: fraud_prevention의 "보이스피싱")은 그 개념의 모든 구간이
    항상 똑같은 라벨("보이스피싱 핵심 포인트")로 보이는 문제가 있었다(실제 자막 내용은
    구간마다 다른데도). `_extract_highlight()`는 자막에서 `_strip_particle()`로 조사를
    떼고(예: "잔액을" → "잔액"), `_PREDICATE_SUFFIX_RE`로 동사/형용사 활용형("있습니다",
    "했다" 등)을 거르고, 남은 단어 중 가장 자주(같으면 더 길게) 나온 것을 그 구간의
    라벨로 쓴다. 형태소 분석기 없이 쓰는 간단한 휴리스틱이라 가끔 "기억해"처럼 동사
    형태가 남기도 하지만, 같은 개념 안에서도 구간마다 라벨이 달라지는 효과는 충분했다
    (검증: fraud_prevention 16개 구간이 전부 "보이스피싱"이던 것이 "전화"/"계좌"/
    "체험관"/"피해"/"사기" 등으로 분산됨).
  - 매치된 키워드는 `_extract_highlight()`가 못 찾을 때만(너무 짧은 구간 등) `label`의
    fallback으로 쓴다.
  - **`management/commands/relabel_video_segments.py`**: 이미 저장된
    `VideoSegment.text`(자막 원문)로 `label`만 다시 계산해 갱신한다. 라벨 추출 로직을
    바꿀 때마다 유튜브를 다시 호출할 필요 없이 기존 데이터에 바로 반영할 수 있다.
- **`neuromap/models.py`**: `VideoSegment` 모델 추가 — `concept`(FK), `video_id`,
  `video_title`, `start_seconds`, `end_seconds`, `text`(디버깅용 자막 원문), `score`,
  `label`.
- **`neuromap/management/commands/fetch_video_segments.py`**: 재생목록 URL을 받아
  yt-dlp로 영상 목록(+정식 한국어 제목, flat 추출은 영어 자동번역 제목이 나올 수 있어서
  영상별로 한 번 더 정식 조회)을 가져오고, 영상별로 자막을 받아 분류해 `VideoSegment`로
  저장한다. `--export-json PATH`를 주면 **DB를 전혀 안 건드리고** JSON 파일로만 결과를
  뽑는다(아래 IP 차단 우회용). 영상 단위로 트랜잭션을 커밋해서, 중간에 실패해도 이전에
  받은 영상의 데이터는 보존된다.
- **`neuromap/management/commands/import_video_segments.py`**: 위 JSON 결과 파일을 읽어
  `VideoSegment`로 적재한다. `concept_key`로 `Concept.objects.get(key=...)`를 조회하므로,
  JSON을 만든 컴퓨터와 이 컴퓨터의 DB가 Concept PK가 달라도(독립적으로 시드됐어도) 안전하게
  들어간다.
- **`neuromap/views.py`**: `api_concept_videos` — `GET /graph/api/concept/videos/?concept=<key>`,
  그 개념과 매칭된 구간 중 점수 높은 상위 5개를 반환.
- **`frontend/src/NeuroMapView.vue`**: 상세 모달에 "관련 영상 타임라인" 섹션. 선택한
  개념이 바뀌면 위 API를 호출해 목록을 받고, 1순위 구간을 자동 재생(iframe
  `?start=...&end=...&autoplay=1`)한다. 목록 항목을 클릭하면 그 구간으로 iframe을 바꾼다.
  새 창으로 안 열고 그 자리에서 트리밍된 구간만 재생되도록 한 것이 핵심 요구사항이었다.

### ⚠️ YouTube IP 차단과 `standalone_fetch_video_segments.py`

`youtube-transcript-api`로 자막을 너무 많이 요청하면 YouTube가 그 **IP를 일시 차단**한다
(`RequestBlocked`). 한 컴퓨터에서 여러 번 돌리다 보면 쉽게 걸린다 — yt-dlp 자체 자막
다운로드 경로로 우회를 시도해봐도 동일하게 막히는 걸 확인했다(IP 단위 차단, 라이브러리
문제 아님). 그래서 **다른 컴퓨터(다른 IP)에서 돌려 결과만 JSON으로 가져오는** 방식을
지원한다:

- 프로젝트 루트의 `standalone_fetch_video_segments.py` 하나만 복사하면 된다. Django/이
  프로젝트의 다른 파일이 전혀 필요 없다 — `taxonomy.py`의 분류 로직(CONCEPTS/_RULES/
  classify_script_chunk)을 그대로 옮겨 박아넣은 완전 독립 스크립트다. **원본 `taxonomy.py`를
  고치면 이 파일의 복사본도 같이 맞춰야 한다** (자동 동기화 아님 — 까먹기 쉬운 부분).
- `pip install youtube-transcript-api yt-dlp` 후 `python standalone_fetch_video_segments.py`
  실행하면 기본 재생목록 2개를 처리해 `video_segments_export.json`을 만든다.
- **재시작(resume) 지원**: 같은 `--output` 경로에 이미 결과가 있으면, 거기 기록된
  `processed_video_ids`를 보고 처리 안 된 영상부터 이어서 진행한다. 영상 하나 끝낼 때마다
  바로 저장하므로 중간에 또 차단되거나 에러가 나도 그때까지 진행분은 안전하다. 비공개/
  재생불가 영상(`VideoUnplayable`)은 영원히 못 가져오는 케이스라 "처리됨"으로 표시해서
  다음 실행에서 또 재시도하지 않는다 — 자막 차단(`RequestBlocked`)과는 다르게 처리해야
  한다는 게 직접 겪은 함정이었다.
- 결과 JSON을 받으면 `python manage.py import_video_segments <path>`로 적재한다.

### 현재 데이터 적재 상태

지정 재생목록 2개(영상 42개) 중 **32개 처리 완료, 10개는 영상 자체가 비공개로 전환돼서
영구적으로 자막을 가져올 수 없음**(재시도 무의미, 확인됨). 결과: `VideoSegment` 394개,
53개 개념 중 40개에 영상 매칭됨. 나머지 13개 개념(예: 채권시장 심화, 보험 전략 일부)은
이 두 재생목록 영상으로는 자막에 해당 키워드가 안 나와서 비어 있다 — 영상 타임라인이 없는
개념도 모달이 그 섹션만 안 보여주고 정상 동작하는 걸 확인했다(Playwright로 검증).

## 실행 방법

```bash
# 백엔드
cd skeleton
./venv/Scripts/python manage.py migrate
./venv/Scripts/python manage.py load_data      # 개념/관계/퀴즈 600문항 적재
./venv/Scripts/python manage.py seed_demo      # 데모 유저 + 가상 풀이기록
./venv/Scripts/python manage.py runserver 127.0.0.1:8000

# 프론트엔드 (다른 터미널)
cd frontend
npm install
npm run dev   # http://localhost:5180 (메인 프로젝트의 5173과 충돌하지 않도록 고정 포트 사용)
```

데모 계정: `demo` / `demo1234` (로그인 화면의 "데모 계정으로 바로 체험하기" 버튼)

## 메인 프로젝트로 합칠 때

메인 코드(`13-pjt`)는 읽기만 했고 아래는 실제로 그 코드를 열어 확인한 내용입니다 (추측 아님).

### ⚠️ 먼저 확인할 것 — 이건 코드 변경이 아니라 데이터 마이그레이션입니다

메인의 `graph.Concept`는 `quiz.load_quiz_data`가 weakness 문자열마다
`get_or_create(name=weakness)`로 만들어서 **이미 최대 600개**가 존재할 수 있고, 다음 세
곳이 그 PK를 FK로 참조합니다: `graph.UserKnowledge.concept`, `quiz.QuizQuestion.concept`,
`community.Post.knowledge_tags` (M2M). 600개 Concept을 53개로 재시드하면 이 참조들이
끊어집니다. `db.sqlite3`가 git에 커밋되어 있으니(README 아님, `CLAUDE.md` 참고) 합치기
전에 **이미 쌓인 실제 유저 데이터가 있는지부터 확인하세요.** 데모/개발 데이터뿐이라면
테이블을 비우고 재시드하면 되고, 실 데이터가 있다면 `old_concept → classify_weakness(old_concept.name) → new_concept`
매핑을 만들어 FK를 옮기는 마이그레이션이 필요합니다.

### 모델 차이

- 메인 `Concept`에는 `key` 슬러그가 없고 `name`(unique) + `category` 두 필드뿐입니다.
  이 프로젝트의 `taxonomy.CONCEPTS`의 `key`는 내부 분류용이니, 합칠 때는 macro 개념의
  **한글 이름을 그대로 `Concept.name`** 으로 쓰면 됩니다 (별도 필드 추가 불필요).
- `category` 필드는 지금 의미가 둘로 나뉩니다: `QuizQuestion.category`는 원래 퀴즈 6분류
  (일반/증권/채권/예금적금/보험/부동산)로 **이 프로젝트와 무관하게 그대로 유지**되고,
  `Concept.category`만 그래프 노드 색상용으로 쓰입니다(`graph/views.py:20`,
  `community/serializers.py:141`은 단순 표시용이라 값을 9개 도메인 키로 바꿔도 안전합니다).
  즉 `taxonomy.DOMAINS`의 9개 도메인 키를 `Concept.category`에 그대로 넣으면 됩니다.
- `UserKnowledge`(메인) ↔ `UserConceptKnowledge`(이 프로젝트)는 필드명이 동일
  (`mastery_level`/`correct_count`/`total_attempts`)하지만, 메인의
  `update_mastery()`는 추가로 `user.knowledge_score` 전역 평균을 갱신합니다 — 이 부분은
  **건드리지 말 것** (다른 화면에서 이 값을 쓸 수 있습니다).
- `Relationship`(메인)과 `ConceptRelationship`(이 프로젝트)은 필드명이 완전히 동일
  (`from_concept`/`to_concept`/`relation_type`) — 그대로 복붙해도 됩니다.

### 단계

1. `neuromap/taxonomy.py`를 메인 `skeleton/graph/taxonomy.py`로 복사.
2. 새 관리 커맨드(또는 마이그레이션 data migration)로 `graph.Concept`/`Relationship`을
   53개/71개로 재시드 — `taxonomy.CONCEPTS`의 이름을 `Concept.name`, 도메인 키를
   `Concept.category`로 사용.
3. `quiz/management/commands/load_quiz_data.py` 55번째 줄
   `Concept.objects.get_or_create(name=weakness, ...)` 를
   `Concept.objects.get(name=classify_weakness(weakness))` 로 교체 (2번 단계가 먼저
   끝나 있어야 함 — get_or_create가 아니라 get이라 미리 시드돼 있지 않으면 에러).
   `QuizQuestion.weakness` 필드 자체는 그대로 둡니다 (문항 단위 상세 피드백용).
4. `graph/views.py`의 `api_knowledge_graph`를 이 프로젝트의 `_build_nodes`/`_build_edges`/
   `_compute_insights`/`api_graph` 로직으로 교체. 필드명이 거의 같아서 `nodes[c.name]`
   키를 쓰는 기존 패턴(line 18)과도 그대로 맞습니다.
5. `api_concept_history`를 `graph/views.py`에 추가하고 `graph/urls.py`에
   `path('api/concept/history/', ...)` 등록 — `QuizAttempt` 모델 이름과 FK 경로만 메인
   기준으로 맞추면 로직은 그대로 옮길 수 있습니다.
6. 프론트: `frontend/src/views/graph/KnowledgeGraphView.vue`(현재 332줄)를 이 프로젝트의
   `NeuroMapView.vue`로 교체하거나 부분 이식. `import api from '@/api'` 패턴과
   v-network-graph/d3-force/chart.js·vue-chartjs 스택이 이미 메인 `package.json`에 전부
   있으므로(추가 설치 불필요) 포팅 난이도는 낮습니다. `style.css`(또는 메인의 전역 스타일)에
   `word-break: keep-all` 한 줄 추가도 잊지 말 것.
7. **영상 타임라인 기능**: `VideoSegment` 모델을 메인 `graph` 앱에 추가 — FK는
   `Concept`(메인에는 `key` 필드가 없으므로 FK는 그대로 PK 참조로 잘 동작하지만,
   `import_video_segments.py`가 지금 `Concept.objects.get(key=row['concept_key'])`로
   찾는 부분만 `Concept.objects.get(name=CONCEPTS[row['concept_key']][0])`로 바꿔야
   합니다 — 2번 단계에서 이미 `taxonomy.CONCEPTS`의 이름으로 재시드했다는 전제입니다).
   `fetch_video_segments.py`/`import_video_segments.py`를 메인 `graph/management/commands/`로,
   `api_concept_videos`를 `graph/views.py`에, `path('api/concept/videos/', ...)`를
   `graph/urls.py`에 추가합니다. 이미 모아둔 `video_segments_export.json`(394개 구간,
   40/53개 개념)을 그대로 재사용할 수 있으니 자막을 처음부터 다시 받을 필요는 없습니다 —
   위 `Concept.objects.get(key=...)` → `get(name=...)` 수정만 하고 그 파일로
   `import_video_segments`를 돌리면 됩니다.
