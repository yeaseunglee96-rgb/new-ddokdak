import random
from collections import defaultdict

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import (
    Concept,
    ConceptRelationship,
    QuizAttempt,
    QuizQuestion,
    UserConceptKnowledge,
    VideoSegment,
)
from .taxonomy import DOMAINS


def _has_final_consonant(word: str) -> bool:
    """한글 단어의 마지막 글자에 받침이 있는지 (조사 을/를, 은/는, 이에요/예요 선택용)."""
    last = word[-1]
    if not ("가" <= last <= "힣"):
        return False
    return (ord(last) - ord("가")) % 28 != 0


def _josa(word: str, with_final: str, without_final: str) -> str:
    return with_final if _has_final_consonant(word) else without_final


def _build_nodes(user):
    knowledge_by_concept = {
        uk.concept_id: uk for uk in UserConceptKnowledge.objects.filter(user=user)
    }
    nodes = {}
    for c in Concept.objects.all():
        uk = knowledge_by_concept.get(c.id)
        attempts = uk.total_attempts if uk else 0
        correct = uk.correct_count if uk else 0
        nodes[c.key] = {
            "key": c.key,
            "name": c.name,
            "domain": c.domain,
            "description": c.description,
            "mastery": uk.mastery_level if uk else 0.0,
            "attempts": attempts,
            "is_unlocked": uk is not None,
            # 라플라스 스무딩: 시도 횟수가 적을 때 1번의 운으로 순위가 휘둘리지 않도록 보정한 점수.
            # "가장 취약한 영역"/"허브" 선정처럼 순위를 매길 때만 쓰고, 화면에 보여주는 실제 이해도는 mastery 그대로 사용한다.
            "confidence_mastery": (correct + 1) / (attempts + 2),
        }
    return nodes


def _build_edges():
    edges = []
    for r in ConceptRelationship.objects.select_related("from_concept", "to_concept"):
        edges.append(
            {
                "source": r.from_concept.key,
                "target": r.to_concept.key,
                "type": r.relation_type,
            }
        )
    return edges


def _adjacency(edges):
    adjacency = defaultdict(set)
    for e in edges:
        adjacency[e["source"]].add(e["target"])
        adjacency[e["target"]].add(e["source"])
    return adjacency


def _compute_insights(nodes, edges):
    adjacency = _adjacency(edges)
    attempted = [n for n in nodes.values() if n["attempts"] > 0]
    locked = [n for n in nodes.values() if n["attempts"] == 0]

    # 시도 횟수가 충분한(>=3) 개념을 우선 후보로 삼아, 1~2번의 운으로 "가장 취약한 영역"이
    # 잘못 뽑히는 것을 막는다. 충분한 개념이 없으면 전체 학습 개념 중에서 고른다.
    confident_pool = [n for n in attempted if n["attempts"] >= 3] or attempted
    weakest = min(confident_pool, key=lambda n: n["confidence_mastery"]) if confident_pool else None

    # 잠긴 개념 중, 이미 잘 학습한(>=0.6) 이웃을 가장 많이 가진 개념 = 다음으로 배울 준비가 된 개념
    frontier_scored = []
    for n in locked:
        mastered_neighbors = [
            nb for nb in adjacency.get(n["key"], ())
            if nodes[nb]["attempts"] > 0 and nodes[nb]["mastery"] >= 0.6
        ]
        if mastered_neighbors:
            frontier_scored.append((n, len(mastered_neighbors)))
    frontier_scored.sort(key=lambda pair: -pair[1])
    next_recommended = frontier_scored[0][0] if frontier_scored else None

    # 학습했지만 약한(< 0.5) 개념 중 연결이 가장 많은(허브) 개념 = 보완하면 파급효과가 큰 개념
    weak_attempted = [n for n in confident_pool if n["confidence_mastery"] < 0.5]
    hub = None
    if weak_attempted:
        hub = max(weak_attempted, key=lambda n: len(adjacency.get(n["key"], ())))

    domain_buckets = defaultdict(list)
    for n in nodes.values():
        domain_buckets[n["domain"]].append(n)
    domain_summary = []
    for domain_key, items in domain_buckets.items():
        learned = [n for n in items if n["attempts"] > 0]
        avg_mastery = sum(n["mastery"] for n in learned) / len(learned) if learned else 0.0
        domain_summary.append(
            {
                "domain": domain_key,
                "label": DOMAINS[domain_key]["label"],
                "color": DOMAINS[domain_key]["color"],
                "avg_mastery": round(avg_mastery, 3),
                "coverage": round(len(learned) / len(items), 3),
                "total_concepts": len(items),
            }
        )
    domain_summary.sort(key=lambda d: d["avg_mastery"])

    # kind: 프론트에서 메시지별로 다른 아이콘/색을 붙이는 데 쓴다 (weakest/hub/next/empty)
    messages = []
    if weakest:
        copula = _josa(weakest["name"], "이에요", "예요")
        messages.append(
            {
                "kind": "weakest",
                "text": (
                    f"가장 취약한 영역은 '{weakest['name']}'{copula} (이해도 {round(weakest['mastery'] * 100)}%). "
                    f"관련 퀴즈를 한 번 더 풀어보면 좋아요."
                ),
            }
        )
    if hub and (not weakest or hub["key"] != weakest["key"]):
        topic_josa = _josa(hub["name"], "은", "는")
        messages.append(
            {
                "kind": "hub",
                "text": (
                    f"'{hub['name']}'{topic_josa} 여러 개념과 연결된 핵심 영역인데 아직 약해요. "
                    f"이 개념을 보완하면 주변 영역까지 한 번에 좋아질 수 있어요."
                ),
            }
        )
    if next_recommended:
        object_josa = _josa(next_recommended["name"], "을", "를")
        messages.append(
            {
                "kind": "next",
                "text": f"지금까지 학습한 내용으로 보면, 다음 단계로 '{next_recommended['name']}'{object_josa} 배울 준비가 되어 있어요.",
            }
        )
    if not messages:
        messages.append({"kind": "empty", "text": "아직 학습한 개념이 없어요. 퀴즈를 풀면 지식 지도가 채워지기 시작해요!"})

    return {
        "weakest": weakest["key"] if weakest else None,
        "hub": hub["key"] if hub else None,
        "next_recommended": next_recommended["key"] if next_recommended else None,
        "domain_summary": domain_summary,
        "messages": messages,
    }


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def api_graph(request):
    """53개 매크로 개념 노드 + curated 엣지 + 인사이트를 반환한다."""
    nodes = _build_nodes(request.user)
    edges = _build_edges()
    insights = _compute_insights(nodes, edges)

    attempted = [n for n in nodes.values() if n["attempts"] > 0]
    overall_score = sum(n["mastery"] for n in attempted) / len(attempted) if attempted else 0.0

    return Response(
        {"nodes": nodes, "links": edges, "score": overall_score, "insights": insights, "domains": DOMAINS}
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def api_quiz_question(request):
    """퀴즈 1문항을 반환한다. ?concept=<key> 로 특정 개념을 지정할 수 있다."""
    concept_key = request.query_params.get("concept")
    qs = QuizQuestion.objects.all()
    if concept_key:
        qs = qs.filter(concept__key=concept_key)

    question_ids = list(qs.values_list("id", flat=True))
    if not question_ids:
        return Response({"detail": "해당 조건의 문항이 없습니다."}, status=404)

    question = QuizQuestion.objects.get(id=random.choice(question_ids))
    request.session["neuromap_quiz_question_id"] = question.id

    return Response(
        {
            "id": question.id,
            "category": question.category,
            "type": question.type,
            "level": question.level,
            "question": question.question,
            "concept": question.concept.key if question.concept else None,
            "concept_name": question.concept.name if question.concept else None,
            "options": [
                {"id": o.id, "order": o.order, "content": o.content} for o in question.options.all()
            ],
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def api_concept_history(request):
    """이 사용자가 해당 매크로 개념 아래에서 실제로 풀어본 문항들의 세부 weakness 목록.

    그래프 노드의 마스터리는 평균 % 한 줄로만 보여주지만, 그 뒤에는 실제로
    어떤 세부 개념을 맞혔고 어떤 걸 틀렸는지가 DB(QuizAttempt)에 남아있다.
    상세 패널에서 이 목록을 보여줘서 "왜 이 마스터리 점수가 나왔는지"를 알 수 있게 한다.
    """
    concept_key = request.query_params.get("concept")
    if not concept_key:
        return Response({"detail": "concept query param이 필요합니다."}, status=400)

    attempts = (
        QuizAttempt.objects.filter(user=request.user, question__concept__key=concept_key)
        .select_related("question")
        .order_by("question_id", "-answered_at")
    )

    seen_question_ids = set()
    items = []
    for a in attempts:
        if a.question_id in seen_question_ids:
            continue  # 같은 문항을 여러 번 풀었으면 가장 최근 결과만 사용
        seen_question_ids.add(a.question_id)
        items.append(
            {
                "question_id": a.question_id,
                "weakness": a.question.weakness,
                "level": a.question.level,
                "is_correct": a.is_correct,
                "answered_at": a.answered_at,
            }
        )

    items.sort(key=lambda i: (i["is_correct"], i["weakness"]))
    return Response({"concept": concept_key, "items": items})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def api_concept_videos(request):
    """이 매크로 개념과 매칭된 추천 영상 구간 목록 (점수 높은 순 상위 5개).

    프론트는 start_seconds로 https://youtu.be/{video_id}?t={start_seconds} 링크를 만들어
    그 타임라인부터 바로 재생되게 한다.
    """
    concept_key = request.query_params.get("concept")
    if not concept_key:
        return Response({"detail": "concept query param이 필요합니다."}, status=400)

    segments = VideoSegment.objects.filter(concept__key=concept_key).order_by("-score")[:5]
    return Response(
        {
            "concept": concept_key,
            "items": [
                {
                    "video_id": s.video_id,
                    "video_title": s.video_title,
                    "start_seconds": s.start_seconds,
                    "end_seconds": s.end_seconds,
                    # 같은 영상에서 여러 구간이 매칭되면 제목이 전부 똑같아서 구분이 안 되므로,
                    # 그 구간을 대표하는 키워드로 "OOO 핵심 포인트" 같은 짧은 제목을 만들어 보여준다.
                    "point": f"{s.label} 핵심 포인트",
                }
                for s in segments
            ],
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def api_quiz_answer(request):
    question_id = request.session.pop("neuromap_quiz_question_id", None)
    if question_id is None:
        return Response({"detail": "진행 중인 문제가 없습니다."}, status=400)

    selected_option_id = request.data.get("option_id")
    question = QuizQuestion.objects.get(id=question_id)
    selected_option = question.options.filter(id=selected_option_id).first()
    is_correct = bool(selected_option and selected_option.is_correct)

    QuizAttempt.objects.create(
        user=request.user, question=question, selected_option=selected_option, is_correct=is_correct
    )

    mastery = None
    if question.concept:
        knowledge, _ = UserConceptKnowledge.objects.get_or_create(user=request.user, concept=question.concept)
        knowledge.update_mastery(is_correct)
        mastery = knowledge.mastery_level

    return Response(
        {
            "is_correct": is_correct,
            "correct_option_id": question.options.filter(is_correct=True).first().id,
            "explanation": question.explanation,
            "feedback": question.feedback,
            "concept": question.concept.key if question.concept else None,
            "mastery": mastery,
        }
    )
