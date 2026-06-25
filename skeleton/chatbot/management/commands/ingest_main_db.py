"""메인 프로젝트의 '서비스 지식'만 KnowledgeDocument로 색인한다.

메인 프로젝트에 병합된 뒤로는 같은 프로세스·같은 DB이므로 raw sqlite3로 별도 파일을 여는
대신 각 앱(finlife/graph/quiz/commodity)의 Django ORM 모델을 그대로 조회한다. 이렇게 해야
``DB_ENGINE=mysql`` 배포 환경(= db.sqlite3 파일 자체가 없음)에서도 그대로 동작한다.

절대 색인하지 않는 것: accounts_user(비밀번호 등 계정정보), community_post/comment(개인 글),
quiz_quizattempt(개인 풀이 이력), QuizOption.content/QuizQuestion.answer_index
(퀴즈 정답 유출 방지), recommend_portfolio/buddy_pet(개인 자산/캐릭터 데이터).

실행: python manage.py ingest_main_db
"""
from collections import defaultdict

from django.core.management.base import BaseCommand

from chatbot.models import KnowledgeDocument
from commodity.models import CommodityPrice
from finlife.models import DepositProducts, SavingProducts
from graph.models import Concept, Relationship
from quiz.models import QuizQuestion

MANAGED_CATEGORIES = ["finlife", "concept", "quiz", "commodity", "service_guide"]

SERVICE_GUIDE_DOCS = [
    {
        "source_id": "diagnosis",
        "route_name": "portfolio-diagnosis",
        "title": "자산 건강검진(포트폴리오 진단)",
        "content": (
            "부동산, 예적금, 주식, 보험 등 내 자산 비중을 입력하면 AI가 포트폴리오 상태를 진단하고 "
            "3단계 처방전(Action Plan)을 알려줍니다. 워렌 버핏 등 유명 투자자의 13F 공시 비중과도 "
            "비교해 볼 수 있습니다. 로그인이 필요합니다. 이동: /diagnosis"
        ),
    },
    {
        "source_id": "graph",
        "route_name": "knowledge-graph",
        "title": "지식그래프(금융 뇌신경망 맵)",
        "content": (
            "퀴즈를 풀면 정답률에 따라 금융 개념 노드의 건강도(이해도)가 올라가고, 그 결과가 "
            "지식그래프에 시각화됩니다. 어떤 개념이 약한지 한눈에 확인하고 다음에 어떤 걸 공부하면 "
            "좋을지 추천받을 수 있습니다. 로그인이 필요합니다. 이동: /graph"
        ),
    },
    {
        "source_id": "quiz",
        "route_name": "quiz",
        "title": "금융 퀴즈",
        "content": (
            "일반/증권/채권/예금·적금/보험/부동산 등 다양한 분야의 금융 퀴즈를 풉니다. 정답을 맞히면 "
            "포인트를 얻고 지식그래프의 이해도가 올라갑니다. 로그인이 필요합니다. 이동: /quiz"
        ),
    },
    {
        "source_id": "finlife",
        "route_name": "financial-products",
        "title": "금융 약국(예적금 상품 비교)",
        "content": (
            "금융감독원 공시 데이터를 기반으로 정기예금/적금 상품을 우대금리순으로 비교할 수 있습니다. "
            "상품을 눌러 가입조건, 우대조건, 금리 옵션을 상세히 볼 수 있고, 가입 페이지로 바로 연결됩니다. "
            "로그인 없이도 조회 가능합니다. 이동: /finlife"
        ),
    },
    {
        "source_id": "bank-map",
        "route_name": "bank-map",
        "title": "은행 지도(근처 은행 찾기)",
        "content": "예적금 상품 조회 화면에서 근처 은행 지점을 검색하고 길찾기를 할 수 있습니다. 이동: /finlife/banks",
    },
    {
        "source_id": "community",
        "route_name": "community",
        "title": "커뮤니티",
        "content": "자산(종목)별로 투자 의견을 나누는 게시판입니다. 게시글/댓글 작성, 투자 성향 분석을 볼 수 있습니다. 이동: /community",
    },
    {
        "source_id": "buddy",
        "route_name": "buddy",
        "title": "버디(반려동물)",
        "content": (
            "포인트로 반려동물을 입양해 먹이주기/놀아주기로 키우는 기능입니다. 레벨이 오르면 금융 뉴스, "
            "종목 추천 같은 혜택이 열립니다. 옷/아이템은 버디 상점에서 구매합니다. 로그인이 필요합니다. "
            "이동: /buddy (상점은 /buddy/shop)"
        ),
    },
    {
        "source_id": "recommend",
        "route_name": "recommendation",
        "title": "맞춤 추천",
        "content": "포트폴리오 진단 결과를 바탕으로 자산군/종목을 추천받는 화면입니다. 로그인이 필요합니다. 이동: /recommend",
    },
    {
        "source_id": "etf",
        "route_name": "etf-index",
        "title": "ETF",
        "content": "ETF 목록과 실시간 시세를 조회할 수 있습니다. 이동: /etf",
    },
    {
        "source_id": "video",
        "route_name": "video-search",
        "title": "금융 영상 추천",
        "content": "내 지식그래프의 약점에 맞는 금융 학습 유튜브 영상을 검색/추천받습니다. 나중에 볼 영상은 저장하고, 채널은 즐겨찾기할 수 있습니다. 이동: /search (저장: /saved, 채널: /channels)",
    },
    {
        "source_id": "privacy-guide",
        "route_name": "privacy-guide",
        "title": "개인정보 안내",
        "content": (
            "개인정보 수집·이용 목적, 보관 기간, 제3자 제공 여부 등 개인정보 처리방침은 "
            "별도의 안내 페이지에 정리되어 있습니다. 개인정보 관련 질문에는 이 안내 페이지로 연결합니다."
        ),
    },
    {
        "source_id": "asset-upload-guide",
        "route_name": "asset-upload-guide",
        "title": "자산 등록(업로드) 방법 안내",
        "content": (
            "부동산/예적금/주식/보험 등 내 자산을 똑디에 등록(업로드)하는 구체적인 방법은 "
            "별도의 안내 페이지에 정리되어 있습니다. 자산 등록 방법을 물으면 이 안내 페이지로 연결합니다."
        ),
    },
]


class Command(BaseCommand):
    help = "메인 프로젝트 DB에서 서비스 지식(상품/개념/퀴즈설명/시세)만 ORM으로 읽어 RAG 색인을 만든다."

    def handle(self, *args, **options):
        docs = []
        docs += self._build_finlife_docs()
        docs += self._build_concept_docs()
        docs += self._build_quiz_docs()
        docs += self._build_commodity_docs()
        docs += self._build_service_guide_docs()

        KnowledgeDocument.objects.filter(category__in=MANAGED_CATEGORIES).delete()
        KnowledgeDocument.objects.bulk_create([KnowledgeDocument(**d) for d in docs])

        counts = defaultdict(int)
        for d in docs:
            counts[d["category"]] += 1
        for category, count in counts.items():
            self.stdout.write(f"  - {category}: {count}건")
        self.stdout.write(self.style.SUCCESS(f"총 {len(docs)}개 문서 색인 완료."))

    # ── finlife: 예적금 상품 + 옵션 합쳐 상품당 문서 1개 ──────────────────
    def _build_finlife_docs(self):
        docs = []
        docs += self._build_product_docs("deposit", DepositProducts, option_extra_attrs=())
        docs += self._build_product_docs("saving", SavingProducts, option_extra_attrs=("rsrv_type_nm",))
        return docs

    def _build_product_docs(self, kind, product_model, option_extra_attrs):
        docs = []
        # related_name='options' (finlife.models) — prefetch로 상품당 N+1 쿼리 방지.
        for product in product_model.objects.prefetch_related("options").all():
            option_lines = []
            for opt in product.options.all():
                extra = " / ".join(
                    f"{attr}={getattr(opt, attr)}"
                    for attr in option_extra_attrs
                    if getattr(opt, attr, None) is not None
                )
                extra_part = f" ({extra})" if extra else ""
                option_lines.append(
                    f"{opt.save_trm}개월{extra_part}: 기본금리 {opt.intr_rate}%, 최고금리 {opt.intr_rate2}%"
                )
            options_text = "; ".join(option_lines) if option_lines else "금리 옵션 정보 없음"

            content = (
                f"{product.kor_co_nm}의 {product.fin_prdt_nm} ({'정기예금' if kind == 'deposit' else '적금'}). "
                f"상품 설명: {product.etc_note}. 가입 대상: {product.join_member}. 가입 방법: {product.join_way}. "
                f"우대조건: {product.spcl_cnd}. 금리 옵션: {options_text}."
            )
            docs.append({
                "category": "finlife",
                "source_id": f"{kind}:{product.fin_prdt_cd}",
                "title": f"{product.kor_co_nm} {product.fin_prdt_nm}",
                "content": content,
                "route_name": "financial-products",
            })
        return docs

    # ── graph: 개념 + 연결된 개념 목록 ─────────────────────────────
    def _build_concept_docs(self):
        concepts = {c.id: c for c in Concept.objects.all()}
        related = defaultdict(set)
        for rel in Relationship.objects.all():
            from_concept = concepts.get(rel.from_concept_id)
            to_concept = concepts.get(rel.to_concept_id)
            if from_concept and to_concept:
                related[rel.from_concept_id].add(to_concept.name)
                related[rel.to_concept_id].add(from_concept.name)

        docs = []
        for concept_id, concept in concepts.items():
            related_text = ", ".join(sorted(related.get(concept_id, []))) or "없음"
            content = f"{concept.name}은(는) '{concept.category}' 분야의 금융 개념입니다. {concept.description} 관련 개념: {related_text}."
            docs.append({
                "category": "concept",
                "source_id": str(concept_id),
                "title": concept.name,
                "content": content,
                "route_name": "knowledge-graph",
            })
        return docs

    # ── quiz: 정답(answer_index)/선택지(QuizOption)는 절대 포함하지 않음 ──
    def _build_quiz_docs(self):
        docs = []
        for q in QuizQuestion.objects.all().only(
            "id", "category", "type", "level", "question", "explanation", "weakness", "feedback"
        ):
            content = (
                f"[{q.category}/{q.type}/레벨{q.level}] 문제: {q.question} "
                f"해설: {q.explanation} 핵심 개념: {q.weakness}. 피드백: {q.feedback}"
            )
            docs.append({
                "category": "quiz",
                "source_id": str(q.id),
                "title": f"퀴즈 #{q.id} ({q.weakness})",
                "content": content,
                "route_name": "quiz",
            })
        return docs

    # ── commodity: 일별 전량이 아니라 자산별 추세 요약 ───────────────────
    def _build_commodity_docs(self):
        prices_by_asset = defaultdict(list)
        for row in CommodityPrice.objects.order_by("date").values("asset_type", "date", "price"):
            prices_by_asset[row["asset_type"]].append((row["date"], float(row["price"])))

        docs = []
        for asset_type, prices in prices_by_asset.items():
            recent = prices[-30:]
            if not recent:
                continue
            latest_date, latest_price = recent[-1]
            values = [p for _, p in recent]
            label = "금" if asset_type == "gold" else "은" if asset_type == "silver" else asset_type
            content = (
                f"{label} 시세: 최근 데이터 기준 {latest_date} 가격은 {latest_price}. "
                f"최근 30거래일 최저 {min(values)}, 최고 {max(values)}, 평균 {sum(values)/len(values):.2f}."
            )
            docs.append({
                "category": "commodity",
                "source_id": asset_type,
                "title": f"{label} 시세 추세",
                "content": content,
                "route_name": "",
            })
        return docs

    def _build_service_guide_docs(self):
        return [
            {
                "category": "service_guide",
                "source_id": d["source_id"],
                "title": d["title"],
                "content": d["content"],
                "route_name": d["route_name"],
            }
            for d in SERVICE_GUIDE_DOCS
        ]
