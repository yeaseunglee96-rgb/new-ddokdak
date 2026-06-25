"""처방전(개인화 리밸런싱 추천) / 시황분석(리스크 리포트) 생성.

LLM 호출은 ``chatbot/services/gms_client.py``(GMS, SSAFY 게이트웨이)를 그대로 import해
재사용한다 — 챗봇 앱 코드는 수정하지 않는다. 메인 프로젝트의 다른 AI 기능(quiz/buddy/etf/
community)은 ``community/llm.py``의 Upstage 기반 클라이언트를 그대로 쓰고, 처방전만 별도로
GMS를 쓰도록 분리했다. 뉴스 정규화(``_normalize_naver_news``)는 LLM 클라이언트와 무관해
그대로 재사용한다. ``community/llm.py``의 뉴스 수집 함수는 고정된 일반 금융뉴스 쿼리만
지원해 사용자별 보유자산/리스크 키워드 검색에는 맞지 않으므로, 뉴스 검색 자체는 같은 Naver
News API를 이 모듈에서 별도로 호출한다.
"""
import json

import requests
from django.conf import settings

from chatbot.services import gms_client
from community.llm import _normalize_naver_news

from . import data_sources


def _search_news(keywords, limit=8):
    client_id = settings.NAVER_CLIENT_ID
    client_secret = settings.NAVER_CLIENT_SECRET
    if not client_id or not client_secret:
        return []

    headers = {"X-Naver-Client-Id": client_id, "X-Naver-Client-Secret": client_secret}
    articles, seen = [], set()
    for keyword in keywords:
        try:
            resp = requests.get(
                "https://openapi.naver.com/v1/search/news.json",
                headers=headers,
                params={"query": keyword, "display": 10, "start": 1, "sort": "date"},
                timeout=10,
            )
            resp.raise_for_status()
            raw_items = resp.json().get("items", [])
        except Exception as e:  # noqa: BLE001
            print(f"[처방전 뉴스 검색 실패: {keyword}] {e}")
            raw_items = []

        for raw_item in raw_items:
            article = _normalize_naver_news(raw_item)
            if not article or article["url"] in seen:
                continue
            seen.add(article["url"])
            articles.append(article)
            if len(articles) >= limit:
                return articles
    return articles


_PRESCRIPTION_PROMPT_DETAILED = """당신은 시니어 맞춤형 금융 주치의 '똑디'입니다.
아래 사용자 본인의 데이터만 근거로, 실제 의사의 처방전과 같은 형식으로 안정적인 투자 처방전을
작성하세요.

[원칙]
1. 사용자가 이미 잘 알고 있는 자산(보유 비중이 높거나 퀴즈 강점 개념과 연결된 자산)의 비중을
   더 늘리는 방향을 우선 처방하세요 — 낯선 자산보다 잘 아는 자산이 안정적입니다.
2. 한쪽 자산에 지나치게 편중되어 있다면(특정 유형이 전체의 50% 이상) 분산 투자를 처방하세요.
3. 이 사용자는 세부 종목/상품명까지 처방 가능한 등급입니다 — 구체적인 종목명/상품명을 명시하세요.

[사용자 데이터]
{profile_json}

[출력 형식 — JSON만, 처방전 형식]
{{
  "diagnosis": "진단 소견 (의사가 진단하듯 현재 자산/지식 상태를 300자 이내로)",
  "prescription_items": [
    {{"name": "종목/상품명", "dosage": "처방 비중(예: 보유자산의 10%)", "instruction": "구체적 실행 방법"}}
  ],
  "precautions": ["주의사항 1", "주의사항 2"],
  "follow_up": "다음 재처방(재진) 권장 시점/조건"
}}
"""

_PRESCRIPTION_PROMPT_BROAD = """당신은 시니어 맞춤형 금융 주치의 '똑디'입니다.
아래 사용자 본인의 데이터만 근거로, 실제 의사의 처방전과 같은 형식으로 안정적인 투자 처방전을
작성하세요.

[원칙]
1. 사용자가 이미 잘 알고 있는 자산(보유 비중이 높거나 퀴즈 강점 개념과 연결된 자산)의 비중을
   더 늘리는 방향을 우선 처방하세요.
2. 한쪽 자산에 지나치게 편중되어 있다면(특정 유형이 전체의 50% 이상) 분산 투자를 처방하세요.
3. 이 사용자는 아직 레벨이 낮아 세부 종목명 대신 산업/카테고리 단위로만 처방하세요(예: "반도체
   ETF" o, "삼성전자" x).
4. precautions에 레벨을 올리면 세부 종목 처방이 열린다는 안내를 반드시 포함하세요.

[사용자 데이터]
{profile_json}

[출력 형식 — JSON만, 처방전 형식]
{{
  "diagnosis": "진단 소견 (의사가 진단하듯 현재 자산/지식 상태를 300자 이내로)",
  "prescription_items": [
    {{"name": "산업/카테고리명", "dosage": "처방 비중(예: 보유자산의 10%)", "instruction": "구체적 실행 방법"}}
  ],
  "precautions": ["주의사항 1", "주의사항 2", "레벨업 시 세부 종목 처방이 열린다는 안내"],
  "follow_up": "다음 재처방(재진) 권장 시점/조건"
}}
"""

_MARKET_REPORT_PROMPT = """당신은 글로벌 리스크 분석가 '똑디'입니다.
아래 뉴스와 사용자의 보유 자산을 근거로, 보유 자산과 연관된 리스크를 보고서로 작성하세요.
전쟁/유가/공급망/정치 등 거시 리스크가 사용자의 어떤 보유 자산에 어떤 영향을 줄 수 있는지
구체적으로 연결하세요. 근거 없는 추측은 하지 마세요.

[사용자 보유 자산 요약]
{holdings_json}

[관련 뉴스]
{news_json}

[출력 형식 — JSON만]
{{
  "report_summary": "전체 리스크 진단 요약 (300자 이내)",
  "risks": [
    {{"title": "리스크 제목", "category": "전쟁/유가/공급망/정치 등", "description": "설명",
      "related_holdings": ["관련 보유자산명"]}}
  ]
}}
"""


def _call_llm_json(prompt, system_message):
    result = gms_client.chat_json(system_message, [{"role": "user", "content": prompt}])
    if result is None:
        print("[처방전 LLM 호출 실패] GMS 응답 없음 (GMS_API_KEY 미설정 또는 호출 실패)")
    return result


def generate_prescription(user):
    profile = data_sources.collect_user_financial_profile(user)
    is_detailed_tier = user.level >= settings.PRESCRIPTION_TIER_CUTOFF
    prompt_template = _PRESCRIPTION_PROMPT_DETAILED if is_detailed_tier else _PRESCRIPTION_PROMPT_BROAD
    prompt = prompt_template.format(profile_json=json.dumps(profile, ensure_ascii=False))

    result = _call_llm_json(prompt, "자산 리밸런싱 전문가 똑디입니다.")
    return result or {
        "diagnosis": "처방전을 생성하지 못했습니다. 잠시 후 다시 시도해 주세요.",
        "prescription_items": [],
        "precautions": [],
        "follow_up": "",
    }


def generate_market_report(user):
    holdings = data_sources.collect_holdings(user)
    keywords = ["전쟁 유가 공급망", "기준금리 환율 정치"] + [item['item_name'] for item in holdings['items'][:5]]
    news = _search_news(keywords, limit=10)

    prompt = _MARKET_REPORT_PROMPT.format(
        holdings_json=json.dumps(holdings, ensure_ascii=False),
        news_json=json.dumps(news, ensure_ascii=False),
    )
    result = _call_llm_json(prompt, "글로벌 리스크 분석 전문가 똑디입니다.")
    return result or {"report_summary": "시황분석을 생성하지 못했습니다. 잠시 후 다시 시도해 주세요.", "risks": []}
