"""챗봇이 안내할 수 있는 페이지의 닫힌 집합(enum).

frontend/src/router/index.ts를 미러링한다. 동적 파라미터가 필요한 라우트
(profile/:username, community/:assetId/:postId, etf/:ticker, finlife/:type/:finPrdtCd,
video/:id 등)는 챗봇이 임의의 ID를 만들어낼 수 없으므로 제외하고, 고정 경로만 노출한다.
LLM은 이 목록의 name 중 하나(또는 null)만 navigate_to로 고를 수 있고,
chat_service가 이 목록에 실제로 있는지 다시 검증한다 — 목록 밖 값은 전부 무시.

`external: True`인 항목은 서비스 내부 라우트가 아니라 노션 등 외부 안내 페이지(전체 URL)다.
프론트엔드는 external 여부에 따라 router.push 대신 새 탭으로 열어야 한다.
"""

ROUTES = [
    {"name": "home", "path": "/", "label": "홈", "description": "메인 대시보드.", "requires_auth": False, "external": False},
    {"name": "community", "path": "/community", "label": "커뮤니티", "description": "자산별 투자 토론 게시판 목록.", "requires_auth": False, "external": False},
    {"name": "login", "path": "/login", "label": "로그인", "description": "로그인 페이지.", "requires_auth": False, "external": False},
    {"name": "signup", "path": "/signup", "label": "회원가입", "description": "회원가입 페이지.", "requires_auth": False, "external": False},
    {"name": "etf-index", "path": "/etf", "label": "ETF", "description": "ETF 목록 및 시세 조회.", "requires_auth": False, "external": False},
    {"name": "financial-products", "path": "/finlife", "label": "금융 약국(상품 비교)", "description": "정기예금/적금 상품을 금리순으로 비교.", "requires_auth": False, "external": False},
    {"name": "bank-map", "path": "/finlife/banks", "label": "은행 지도", "description": "근처 은행 검색 및 경로 안내.", "requires_auth": False, "external": False},
    {"name": "portfolio-diagnosis", "path": "/diagnosis", "label": "자산 건강검진", "description": "내 자산 구성(부동산/예적금/주식/보험)을 입력해 AI 진단을 받는 곳.", "requires_auth": True, "external": False},
    {"name": "quiz", "path": "/quiz", "label": "금융 퀴즈", "description": "금융 지식 퀴즈를 풀어 지식그래프 이해도를 올리는 곳.", "requires_auth": True, "external": False},
    {"name": "buddy", "path": "/buddy", "label": "버디(반려동물)", "description": "포인트/레벨과 연동된 반려동물 캐릭터와 상호작용.", "requires_auth": True, "external": False},
    {"name": "buddy-shop", "path": "/buddy/shop", "label": "버디 상점", "description": "포인트로 반려동물 옷/아이템을 구매하는 상점.", "requires_auth": True, "external": False},
    {"name": "knowledge-graph", "path": "/graph", "label": "지식그래프", "description": "퀴즈 결과 기반 금융 지식 이해도를 시각화한 그래프.", "requires_auth": True, "external": False},
    {"name": "recommendation", "path": "/recommend", "label": "맞춤 추천", "description": "포트폴리오 분석 기반 자산/종목 추천.", "requires_auth": True, "external": False},
    {"name": "video-search", "path": "/search", "label": "영상 검색", "description": "금융 학습 유튜브 영상 검색.", "requires_auth": False, "external": False},
    {"name": "video-saved", "path": "/saved", "label": "저장한 영상", "description": "나중에 볼 영상 목록.", "requires_auth": False, "external": False},
    {"name": "favorite-channels", "path": "/channels", "label": "관심 채널", "description": "즐겨찾기한 유튜브 채널 목록.", "requires_auth": False, "external": False},
    {
        "name": "privacy-guide",
        "path": "https://chatter-punishment-49b.notion.site/3899cdb7e2a88149b7e7da1a84160105?source=copy_link",
        "label": "개인정보 안내",
        "description": "개인정보 수집·이용·처리방침에 대해 물어보면 안내하는 외부 노션 페이지.",
        "requires_auth": False,
        "external": True,
    },
    {
        "name": "asset-upload-guide",
        "path": "https://chatter-punishment-49b.notion.site/3899cdb7e2a881a29ef5d13b25cf0135?source=copy_link",
        "label": "자산 등록 방법 안내",
        "description": "내 자산(부동산/예적금/주식/보험 등)을 어떻게 업로드/등록하는지 물어보면 안내하는 외부 노션 페이지.",
        "requires_auth": False,
        "external": True,
    },
]

ROUTES_BY_NAME = {r["name"]: r for r in ROUTES}


def get_route(name: str | None):
    if not name:
        return None
    return ROUTES_BY_NAME.get(name)


def routes_prompt_block() -> str:
    """LLM 프롬프트에 넣을 라우트 목록 텍스트."""
    lines = []
    for r in ROUTES:
        tag = " [외부 링크]" if r["external"] else ""
        lines.append(f'- name="{r["name"]}"{tag}: {r["label"]} ({r["path"]}) — {r["description"]}')
    return "\n".join(lines)
