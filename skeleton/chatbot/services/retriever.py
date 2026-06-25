"""의존성 없는 순수 Python BM25 검색기 (음절 bigram 토큰화).

검색은 GMS를 전혀 호출하지 않는다 — 챗봇 한 턴당 GMS 호출을 메인 응답 생성 1회로
최소화하기 위해, 한때 적용했던 임베딩 코사인 유사도 검색(GMS 임베딩 API 호출 필요)을
걷어내고 로컬 전용 BM25로 되돌렸다(자세한 배경은 ARCHIVE.md 참고). 코퍼스 규모(상품
수백 + 개념/퀴즈 1300여 건 + 가이드 10여 개)는 메모리 전체 로드로 충분히 빠르다.

토큰화는 어절이 아니라 음절 bigram이다. 한국어는 조사/어미가 단어에 그대로 붙는
교착어라(`예금은`, `예금에`) 어절 단위 토큰화로는 질의 `예금`과 문서 토큰 `예금은`이
정확히 일치하지 않아 재현율이 떨어진다. 음절 2-gram 슬라이딩 윈도우
(`정기예금은` → `정기/기예/예금/금은`)는 조사가 붙어도 어근 부분이 그대로 bigram으로
쪼개져 나오므로, 형태소 분석기 없이도 이 문제를 크게 줄인다.
"""
import math
import re
from collections import Counter

from django.db.models import Count, Max

from ..models import KnowledgeDocument

_CLEAN_RE = re.compile(r"[^\w가-힣]+")
_NGRAM_N = 2
_K1 = 1.5
_B = 0.75

# 1위 점수 대비 너무 약하게만 겹치는 문서는 컨텍스트 noise로 보고 제외.
_MIN_SCORE_RATIO = 0.20

_cache = {
    "signature": None,
    "doc_ids": [],
    "doc_meta": {},
    "doc_tokens": {},
    "doc_len": {},
    "avg_len": 0.0,
    "df": Counter(),
    "n_docs": 0,
}


def _char_ngrams(text: str, n: int = _NGRAM_N) -> list[str]:
    cleaned = _CLEAN_RE.sub(" ", text.lower())
    tokens = []
    for run in cleaned.split():
        if len(run) <= n:
            tokens.append(run)
        else:
            tokens.extend(run[i:i + n] for i in range(len(run) - n + 1))
    return tokens


def _current_signature():
    agg = KnowledgeDocument.objects.aggregate(cnt=Count("id"), latest=Max("updated_at"))
    return (agg["cnt"], agg["latest"])


def _build_index():
    docs = list(KnowledgeDocument.objects.all().values(
        "id", "title", "content", "category", "route_name"
    ))

    doc_ids = []
    doc_meta = {}
    doc_tokens = {}
    doc_len = {}
    df = Counter()
    total_len = 0

    for doc in docs:
        tokens = _char_ngrams(f"{doc['title']} {doc['content']}")
        counts = Counter(tokens)
        doc_ids.append(doc["id"])
        doc_meta[doc["id"]] = doc
        doc_tokens[doc["id"]] = counts
        doc_len[doc["id"]] = len(tokens)
        total_len += len(tokens)
        for term in counts:
            df[term] += 1

    _cache.update({
        "signature": _current_signature(),
        "doc_ids": doc_ids,
        "doc_meta": doc_meta,
        "doc_tokens": doc_tokens,
        "doc_len": doc_len,
        "avg_len": (total_len / len(doc_ids)) if doc_ids else 0.0,
        "df": df,
        "n_docs": len(doc_ids),
    })


def _ensure_index():
    if _cache["signature"] != _current_signature():
        _build_index()


def search(query: str, top_k: int = 5, category: str | None = None) -> list[dict]:
    """질의어와 관련된 문서 top_k를 BM25 점수 내림차순으로 반환."""
    _ensure_index()

    n_docs = _cache["n_docs"]
    if n_docs == 0:
        return []

    query_terms = _char_ngrams(query)
    if not query_terms:
        return []

    avg_len = _cache["avg_len"] or 1.0
    scores = {}

    for doc_id in _cache["doc_ids"]:
        if category and _cache["doc_meta"][doc_id]["category"] != category:
            continue
        counts = _cache["doc_tokens"][doc_id]
        dl = _cache["doc_len"][doc_id] or 1
        score = 0.0
        for term in query_terms:
            tf = counts.get(term, 0)
            if tf == 0:
                continue
            df = _cache["df"].get(term, 0)
            idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1)
            score += idf * (tf * (_K1 + 1)) / (tf + _K1 * (1 - _B + _B * dl / avg_len))
        if score > 0:
            scores[doc_id] = score

    if not scores:
        return []

    top_score = max(scores.values())
    cutoff = top_score * _MIN_SCORE_RATIO
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    return [
        {**_cache["doc_meta"][doc_id], "score": score}
        for doc_id, score in ranked[:top_k]
        if score >= cutoff
    ]
