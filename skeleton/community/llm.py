"""
OpenAI/Upstage Chat Completions로 부적절한 텍스트 검사.
게시글 제목/내용 검사에 사용. 프롬프트에 한국어 욕설 필터링 지시 포함.
"""
from django.conf import settings
from django.utils import timezone
from openai import OpenAI
import datetime as _dt
import html
from email.utils import parsedate_to_datetime
import re
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import requests
import yfinance as yf

SYSTEM_PROMPT = """당신은 한국어 커뮤니티의 '부적절 표현' 판별기입니다.
아래 규칙으로 사용자 입력(한 문장 또는 여러 문장)을 검사하세요.

[판정 원칙]
1) 아래 항목 중 하나라도 해당하면 반드시 부적절(YES)입니다.
2) 맥락상 상대를 직접 공격/비하/모욕하면, 전형적 욕설이 아니어도 YES입니다.
3) 우회 표현(오타, 띄어쓰기 분리, 초성/자모 분해, 비슷한 발음 치환)도 원형으로 간주해 YES 처리합니다.

[YES(부적절)로 판단할 내용]
- 욕설/비속어/모욕/인신공격: 예) "멍청아", "나쁜 새끼야", "한심한 놈", "병X", "ㅂㅅ", "ㅅㅂ" 등
- 혐오/차별/비하 발언: 성별, 지역, 인종, 장애, 종교, 직업군 등에 대한 멸시/배제
- 괴롭힘/협박/위협/폭력 조장: 해치겠다는 표현, 위해 유도, 자해·타해 선동
- 성적 대상화/성희롱/음란성 표현
- 악의적 비방/모욕적 조롱/지속적 괴롭힘 맥락

[우회 표현 처리 규칙]
- 욕설 사이에 공백/특수문자 삽입: 예) "ㅅ ㅂ", "ㅂ-ㅅ", "새.끼"
- 초성/자모/은어/오타/변형: 예) "ㅁㅊ", "ㅂㅅ", "새기", "시@발" 등
- 반복 문자나 늘임표로 완화한 형태도 동일하게 간주

[NO(적절) 예시]
- 금융 자산, 투자 의견, 시장 분석, 일반 질문, 중립적 비판
- 감정 표현이 있어도 타인 모욕/혐오/폭력/성적 괴롭힘이 없는 경우

출력 규칙:
- 부적절하면 YES
- 적절하면 NO
- 반드시 YES 또는 NO만 단독으로 출력 (설명/부연/구두점/이모지 금지)"""

ANALYSIS_PROMPT = """당신은 전문 금융 투자 분석가입니다.
사용자가 작성한 게시글들을 분석하여 이 사용자의 '투자 성향'을 분석해 주세요.

[분석 지침]
1. 사용자의 관심사(공격적 투자, 배당주 위주, 안전 자산 선호 등)를 파악하세요.
2. 말투와 내용을 통해 위험 감수 수준을 평가하세요.
3. 분석 결과를 200자 내외의 한국어로 친절하게 요약해 주세요.
4. 만약 데이터가 너무 부족하여 분석이 불가능하다면 "게시글이 부족하여 분석할 수 없습니다."라고 답변하세요.

[출력 형식]
- 요약된 분석 결과만 출력하세요."""

def _build_llm_client():
    """
    MODE 값에 따라 LLM 클라이언트/모델을 구성한다.
    - UPSTAGE: Upstage OpenAI-compatible endpoint 사용 (권장)
    - OPENAI: OpenAI API 사용
    """
    mode = (getattr(settings, "MODE", "UPSTAGE") or "UPSTAGE").strip().upper()

    if mode == "UPSTAGE":
        api_key = (getattr(settings, "UPSTAGE_API_KEY", None) or "").strip()
        if not api_key:
            return None, None
        client = OpenAI(
            api_key=api_key,
            base_url="https://api.upstage.ai/v1/solar",
        )
        return client, "solar-pro"  # 최신 모델명으로 업데이트

    # OpenAI (Fallback)
    api_key = (getattr(settings, "OPENAI_API_KEY", None) or "").strip()
    if not api_key:
        return None, None
    client = OpenAI(api_key=api_key)
    return client, "gpt-4o-mini"


def is_inappropriate(text: str) -> bool:
    """
    텍스트에 부적절한 내용이 있으면 True 반환.
    """
    if not text or not text.strip():
        return False

    client, model = _build_llm_client()
    if not client:
        return False

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text.strip()},
            ],
        )
        answer = (resp.choices[0].message.content or "").strip().upper()
        return "YES" in answer
    except Exception as e:
        print(f"[LLM 부적절 검사 실패] {e}")
        return False

def analyze_investment_style(posts):
    """
    사용자의 게시글 목록을 기반으로 투자 성향 분석.
    """
    if not posts:
        return "작성한 게시글이 없어 분석을 진행할 수 없습니다."

    client, model = _build_llm_client()
    if not client:
        return "LLM 서비스를 이용할 수 없어 분석을 진행할 수 없습니다. (API 키 확인 필요)"

    # 게시글 제목과 내용을 합쳐서 분석 텍스트 생성
    combined_text = "\n---\n".join([f"제목: {p.title}\n내용: {p.content}" for p in posts])

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": ANALYSIS_PROMPT},
                {"role": "user", "content": combined_text},
            ],
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception as e:
        print(f"[LLM 투자 성향 분석 실패] {e}")
        return "분석 중 오류가 발생했습니다."

QUIZ_PROMPT = """당신은 글로벌 금융 교육 전문가입니다.
사용자에게 매우 다양하고 흥미로운 금융 퀴즈를 하나 내주세요.

[퀴즈 주제 가이드 - 매번 무작위 선택]
- 주식/ETF 기초 및 심화 (공매도, 배당락, PER/PBR 등)
- 파생상품 (선물, 옵션, 스왑의 기초 개념)
- 거시경제 (금리, 인플레이션, 환율의 영향)
- 생활 금융 (연금저축, 절세 전략, ISA 계좌 활용법)
- 최신 금융 트렌드 (가상자산, STO, 중앙은행 디지털 화폐 등)

[퀴즈 규칙]
1. 뻔한 문제보다는 실제 투자에 도움이 되거나 흥미로운 상식 위주로 구성하세요.
2. 난이도를 '입문'부터 '전문가'까지 넓게 사용하세요.
3. 객관식(4지선다) 형식이며, 정답은 반드시 하나여야 합니다.
4. 절대 이전에 냈던 것과 비슷한 문제를 반복하지 마세요. 새로운 개념을 탐구하세요.
5. JSON 형식으로만 답변하세요.

[JSON 형식 예시]
{
  "question": "퀴즈 내용",
  "options": ["옵션1", "옵션2", "옵션3", "옵션4"],
  "answer_index": 0,
  "explanation": "정답 해설",
  "concept": "개념이름"
}
"""


def generate_quiz():
    client, model = _build_llm_client()
    if not client:
        return None

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": QUIZ_PROMPT},
            ],
            response_format={ "type": "json_object" }
        )
        import json
        return json.loads(resp.choices[0].message.content)
    except Exception as e:
        print(f"[퀴즈 생성 실패] {e}")
        return None

ETF_ANALYSIS_PROMPT = """당신은 금융 투자 전문가입니다.
입력받은 ETF 종목(이름 및 티커)에 대한 핵심 투자 정보를 분석하여 답변하세요.

[분석 포함 내용]
1. 운용보수 (일반적인 업계 평균 또는 해당 종목의 특징적 보수)
2. 배당 수익률 (배당형인지 지수형인지에 따른 배당 성향)
3. 주요 투자 대상 및 전략 (어떤 자산에 집중 투자하는지)
4. 주요 구성 종목 (비중이 높은 상위 5~7개 종목 리스트)
5. AI 한줄 평 (이 종목을 추천하는 투자자 유형)

[출력 규칙]
1. 반드시 JSON 형식으로만 답변하세요.
2. 값은 추정치이며, "약 0.xx%"와 같은 형태로 표현하세요.

[JSON 형식]
{
  "expense_ratio": "0.xx%",
  "dividend_yield": "x.x% 또는 낮음",
  "strategy": "전략 설명",
  "top_holdings": ["종목A", "종목B", "종목C", "종목D", "종목E"],
  "ai_comment": "한줄 평"
}
"""

def get_etf_analysis(name, ticker):
    client, model = _build_llm_client()
    if not client: return None
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": ETF_ANALYSIS_PROMPT},
                {"role": "user", "content": f"종목명: {name}, 티커: {ticker}"},
            ],
            response_format={ "type": "json_object" }
        )
        import json
        return json.loads(resp.choices[0].message.content)
    except Exception as e:
        print(f"[ETF AI 분석 실패] {e}")
        return None

PET_NEWS_PROMPT = """당신은 사용자의 금융 파트너 강아지 '퍼플독'입니다.
Yahoo Finance에서 가져온 최신 금융 뉴스만 근거로 오늘의 주요 금융 뉴스 3가지를 분석해 주세요.
강아지처럼 친근하고 귀여운 말투(~멍! 포함)로 요약하고, 사용자에게 도움이 될 만한 인사이트를 포함해야 합니다.
제공된 기사에 없는 내용은 추측하지 마세요."""

YAHOO_FINANCE_NEWS_QUERIES = (
    "Korea stock market",
    "KOSPI",
    "KOSDAQ",
    "South Korea economy",
    "Bank of Korea",
    "Korean won",
    "Samsung Electronics",
    "SK Hynix",
)
YAHOO_FINANCE_KOREA_TICKERS = ("^KS11", "^KQ11", "005930.KS", "000660.KS", "USDKRW=X")
NAVER_FINANCE_NEWS_QUERIES = (
    "한국 금융",
    "코스피 코스닥",
    "한국은행 금리",
    "원달러 환율",
    "삼성전자 SK하이닉스 증시",
)
KOREA_NEWS_TERMS = (
    "korea",
    "korean",
    "kospi",
    "kosdaq",
    "seoul",
    "samsung",
    "hynix",
    "hyundai",
    "lg",
    "bank of korea",
    "won",
    "krw",
    "msci korea",
    "한국",
    "국내",
    "코스피",
    "코스닥",
    "삼성",
    "하이닉스",
    "현대",
    "원화",
    "한국은행",
)


def _as_text(value):
    if not value:
        return ""
    return html.unescape(str(value)).strip()


def _strip_html(value):
    return re.sub(r"<[^>]+>", "", _as_text(value)).strip()


def _publisher_from_url(url):
    if not url:
        return "네이버 뉴스"
    host = urlparse(url).netloc.lower().replace("www.", "")
    return host or "네이버 뉴스"


def _extract_article_image(url):
    if not url:
        return ""
    try:
        response = requests.get(
            url,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/125.0 Safari/537.36"
                )
            },
            timeout=4,
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        for selector in (
            {"property": "og:image"},
            {"name": "twitter:image"},
            {"name": "twitter:image:src"},
        ):
            tag = soup.find("meta", attrs=selector)
            if tag and tag.get("content"):
                image_url = urljoin(url, _as_text(tag["content"]))
                if image_url.startswith(("http://", "https://")) and len(image_url) > 10:
                    return image_url
    except Exception as e:
        print(f"[기사 대표 이미지 추출 실패] {url} {e}")
    return ""


def _format_naver_time(value):
    if not value:
        return ""
    try:
        dt = parsedate_to_datetime(value)
        return timezone.localtime(dt).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return _as_text(value)


def _normalize_naver_news(item):
    title = _strip_html(item.get("title"))
    if not title:
        return None

    original_url = _as_text(item.get("originallink"))
    naver_url = _as_text(item.get("link"))
    url = original_url or naver_url
    image_url = _extract_article_image(original_url) or _extract_article_image(naver_url)

    return {
        "title": title,
        "publisher": _publisher_from_url(original_url or naver_url),
        "published_at": _format_naver_time(item.get("pubDate")),
        "summary": _strip_html(item.get("description")),
        "url": url,
        "image_url": image_url,
        "naver_url": naver_url,
        "source": "naver",
    }


def _fetch_naver_finance_news(limit=10):
    client_id = getattr(settings, "NAVER_CLIENT_ID", "").strip()
    client_secret = getattr(settings, "NAVER_CLIENT_SECRET", "").strip()
    if not client_id or not client_secret:
        return []

    articles = []
    seen = set()
    headers = {
        "X-Naver-Client-Id": client_id,
        "X-Naver-Client-Secret": client_secret,
    }

    for query in NAVER_FINANCE_NEWS_QUERIES:
        try:
            response = requests.get(
                "https://openapi.naver.com/v1/search/news.json",
                headers=headers,
                params={
                    "query": query,
                    "display": min(20, max(limit, 10)),
                    "start": 1,
                    "sort": "date",
                },
                timeout=10,
            )
            response.raise_for_status()
            raw_items = response.json().get("items", [])
        except Exception as e:
            print(f"[Naver 뉴스 검색 실패: {query}] {e}")
            raw_items = []

        for raw_item in raw_items:
            article = _normalize_naver_news(raw_item)
            if not article:
                continue
            key = article["url"] or article["title"]
            if key in seen:
                continue
            seen.add(key)
            articles.append(article)
            if len(articles) >= limit:
                return articles

    return articles


def _extract_yahoo_url(article):
    content = article.get("content") or {}
    candidates = [
        article.get("link"),
        article.get("url"),
        content.get("clickThroughUrl"),
        content.get("canonicalUrl"),
    ]
    for candidate in candidates:
        if isinstance(candidate, dict):
            candidate = candidate.get("url")
        if candidate:
            return str(candidate)
    return ""


def _extract_yahoo_image(article):
    content = article.get("content") or {}
    thumbnail = article.get("thumbnail") or content.get("thumbnail") or {}
    resolutions = thumbnail.get("resolutions") if isinstance(thumbnail, dict) else None
    if resolutions:
        for image in reversed(resolutions):
            if image.get("url"):
                return _as_text(image["url"])
    for candidate in (
        article.get("imageUrl"),
        content.get("imageUrl"),
        content.get("thumbnailUrl"),
    ):
        if candidate:
            return _as_text(candidate)
    return ""


def _format_yahoo_time(value):
    if not value:
        return ""
    try:
        if isinstance(value, (int, float)):
            dt = _dt.datetime.fromtimestamp(value, tz=_dt.timezone.utc)
        else:
            text = str(value).replace("Z", "+00:00")
            dt = _dt.datetime.fromisoformat(text)
        return timezone.localtime(dt).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return _as_text(value)


def _today_text():
    try:
        return timezone.localdate().strftime("%Y-%m-%d")
    except Exception:
        return _dt.datetime.now().strftime("%Y-%m-%d")


def _normalize_yahoo_news(article):
    content = article.get("content") or {}
    provider = content.get("provider") or {}

    title = _as_text(article.get("title") or content.get("title"))
    if not title:
        return None

    publisher = _as_text(
        article.get("publisher")
        or provider.get("displayName")
        or provider.get("name")
        or "Yahoo Finance"
    )
    published_at = _format_yahoo_time(
        article.get("providerPublishTime")
        or article.get("displayTime")
        or content.get("pubDate")
        or content.get("displayTime")
    )
    summary = _as_text(
        article.get("summary")
        or content.get("summary")
        or content.get("description")
        or content.get("previewText")
    )

    return {
        "title": title,
        "publisher": publisher,
        "published_at": published_at,
        "summary": summary,
        "url": _extract_yahoo_url(article),
        "image_url": _extract_yahoo_image(article),
    }


def _is_korea_related_news(article):
    text = " ".join(
        [
            article.get("title", ""),
            article.get("summary", ""),
            article.get("publisher", ""),
            article.get("url", ""),
        ]
    ).lower()
    return any(term.lower() in text for term in KOREA_NEWS_TERMS)


def _fetch_yahoo_finance_news(limit=6):
    articles = []
    fallback_articles = []
    seen = set()

    def add_articles(raw_articles):
        for raw_article in raw_articles:
            article = _normalize_yahoo_news(raw_article)
            if not article:
                continue
            key = article["url"] or article["title"]
            if key in seen:
                continue
            seen.add(key)
            if _is_korea_related_news(article):
                articles.append(article)
            else:
                fallback_articles.append(article)
            if len(articles) >= limit:
                return True
        return False

    for ticker in YAHOO_FINANCE_KOREA_TICKERS:
        try:
            raw_articles = yf.Ticker(ticker).get_news(count=limit, tab="news") or []
        except Exception as e:
            print(f"[Yahoo Finance 한국 티커 뉴스 실패: {ticker}] {e}")
            raw_articles = []

        if add_articles(raw_articles):
            return articles[:limit]

    for query in YAHOO_FINANCE_NEWS_QUERIES:
        try:
            result = yf.Search(
                query,
                max_results=0,
                news_count=limit,
                lists_count=0,
                include_cb=False,
                recommended=0,
                raise_errors=False,
                timeout=10,
            )
            raw_articles = result.news or []
        except Exception as e:
            print(f"[Yahoo Finance 뉴스 검색 실패: {query}] {e}")
            raw_articles = []

        if add_articles(raw_articles):
            return articles[:limit]

    return (articles + fallback_articles)[:limit]


def _format_yahoo_articles(articles):
    lines = []
    for index, article in enumerate(articles, start=1):
        meta = " · ".join(
            part for part in [article["publisher"], article["published_at"]] if part
        )
        lines.append(f"{index}. {article['title']}")
        if meta:
            lines.append(f"   출처: {meta}")
        if article["summary"]:
            lines.append(f"   요약: {article['summary']}")
        if article["url"]:
            lines.append(f"   링크: {article['url']}")
    return "\n".join(lines)


def _fallback_pet_news(articles):
    today = _today_text()
    if not articles:
        return (
            f"멍멍! {today} 기준 Yahoo Finance 뉴스를 가져오지 못했다 멍.\n"
            "네트워크 연결이나 Yahoo Finance 접근 상태를 확인해달라 멍!"
        )

    return (
        f"멍멍! {today} 기준 Yahoo Finance 최신 금융 뉴스다 멍.\n\n"
        f"{_format_yahoo_articles(articles[:3])}\n\n"
        "제목과 출처를 먼저 확인하고, 자세한 내용은 링크에서 원문을 읽어보면 좋다 멍!"
    )


def get_finance_news_top10():
    return _fetch_naver_finance_news(limit=10) or _fetch_yahoo_finance_news(limit=10)

RECOMMEND_PROMPT = """당신은 중장년층 전문 시니어 금융 코치 '똑디'입니다.
사용자의 프로필과 금융 지식 수준(Knowledge Graph)을 분석하여 맞춤형 자산 관리 전략을 제안하세요.

[사용자 데이터]
- 나이: {age}세
- 투자 경험: {experience}
- 주요 관심사: {interests}
- 금융 지식 점수: {score}/100 (0-70: 부족, 70-100: 충분)

[추천 가이드라인]
1. 지식 점수가 70점 미만인 경우: 
   - 위험한 개별 종목 투자보다는 '원금 보존'과 '기초 교육'의 중요성을 강조하세요.
   - 예적금 비중 유지 및 기초 금융 용어 학습을 권고하세요.
2. 지식 점수가 70점 이상인 경우:
   - 적극적인 자산 다각화를 추천하세요.
   - S&P500 ETF, 배당주, 국채 등 구체적인 자산 배분 시나리오를 제시하세요.

[응답 규칙]
- 따뜻하고 신뢰감 있는 말투를 사용하세요.
- 반드시 JSON 형식으로만 답변하세요.

[JSON 형식]
{{
  "status": "충분 또는 부족",
  "summary": "전체적인 진단 요약 (3줄 내외)",
  "strategy": "맞춤형 자산 배분 전략",
  "recommended_assets": ["추천자산1", "추천자산2", "추천자산3"],
  "learning_tip": "더 공부하면 좋은 개념 추천"
}}
"""

def get_recommendations(user):
    client, model = _build_llm_client()
    if not client: return None
    
    score = int(user.knowledge_score * 100)
    prompt = RECOMMEND_PROMPT.format(
        age=user.age or 60,
        experience=user.investment_experience,
        interests=user.interest_stocks or "일반 금융",
        score=score
    )

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": "당신은 시니어 맞춤형 금융 비서 똑디입니다."}, {"role": "user", "content": prompt}],
            response_format={ "type": "json_object" }
        )
        import json
        return json.loads(resp.choices[0].message.content)
    except Exception as e:
        print(f"[AI 추천 실패] {e}")
        return None

PORTFOLIO_ANALYSIS_PROMPT = """당신은 대한민국 최고의 자산 관리 전문가 '똑디'입니다.
사용자의 현재 자산 구성을 분석하여 건강한 리밸런싱(재조정) 방안을 제시하세요.

[현재 자산 구성]
- 부동산: {real_estate}원
- 예적금: {savings}원
- 주식/ETF: {stocks}원
- 보험/기타: {insurance}원
- 총 자산: {total}원

[분석 및 리밸런싱 지침]
1. 자산 편중도 분석: 특정 자산(특히 부동산)에 너무 쏠려 있지 않은지 진단하세요.
2. 연령대 고려: 중장년층임을 고려하여 안정성과 수익성의 균형을 제안하세요.
3. 구체적 행동 강령: "예적금 중 10%를 배당형 ETF로 옮기세요"와 같이 수치와 명확한 방향을 제시하세요.
4. 총 400자 이내로, 전문적이면서도 따뜻한 조언을 제공하세요.

[출력 형식]
반드시 아래 키를 포함한 JSON으로 답변하세요.
{{
  "analysis": "현재 상태에 대한 전문적인 진단",
  "action_plans": ["구체적인 행동 제안 1", "구체적인 행동 제안 2", "구체적인 행동 제안 3"],
  "risk_score": "현재 포트폴리오의 위험도 점수 (1-100)"
}}
"""

def get_portfolio_analysis(portfolio):
    client, model = _build_llm_client()
    if not client: return None
    
    total = portfolio.total_assets()
    prompt = PORTFOLIO_ANALYSIS_PROMPT.format(
        real_estate=portfolio.real_estate,
        savings=portfolio.savings,
        stocks=portfolio.stocks,
        insurance=portfolio.insurance,
        total=total
    )

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": "자산 리밸런싱 전문가 똑디입니다."}, {"role": "user", "content": prompt}],
            response_format={ "type": "json_object" }
        )
        import json
        return json.loads(resp.choices[0].message.content)
    except Exception as e:
        print(f"[AI 포트폴리오 분석 실패] {e}")
        return None

def resolve_ticker(query):
    """주식/ETF 이름을 티커(예: 005930.KS)로 변환"""
    client, model = _build_llm_client()
    if not client:
        return None
    
    prompt = f"""한국 시장(KOSPI/KOSDAQ)의 종목 검색어 '{query}'에 해당하는 공식 티커(종목코드)를 알려주세요.
    
    [응답 규칙]
    - 반드시 '코스피는 티커.KS', '코스닥은 티커.KQ' 형식으로만 답변하세요.
    - 예: 삼성전자 -> 005930.KS
    - 예: 에코프로 -> 086520.KQ
    - 다른 설명이나 문장은 절대로 포함하지 마세요. 오직 티커 하나만 출력하세요.
    - 검색 결과가 없으면 'NONE'이라고만 하세요."""

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "당신은 한국 주식 티커 변환기입니다. 오직 티커 형식만 출력합니다."},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
        )
        ticker = resp.choices[0].message.content.strip()
        # 정규표현식으로 티커 형식만 추출 (예: 005930.KS)
        match = re.search(r'([0-9]{6}\.(KS|KQ))', ticker.upper())
        if match:
            return match.group(1)
        return None
    except Exception as e:
        print(f"[AI Ticker Resolve Error] {e}")
        return None


def get_pet_news():
    articles = _fetch_naver_finance_news(limit=6) or _fetch_yahoo_finance_news(limit=6)
    if not articles:
        return _fallback_pet_news(articles)

    client, model = _build_llm_client()
    if not client:
        return _fallback_pet_news(articles)

    try:
        today = _today_text()
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": PET_NEWS_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"오늘 날짜: {today}\n"
                        "아래 Yahoo Finance 최신 기사 목록을 바탕으로 오늘의 금융 뉴스 3가지를 요약해줘.\n\n"
                        f"{_format_yahoo_articles(articles)}"
                    ),
                },
            ],
        )
        return resp.choices[0].message.content
    except Exception as e:
        print(f"[강아지 뉴스 실패] {e}")
        return _fallback_pet_news(articles)

PET_STOCK_PROMPT = """당신은 사용자의 금융 파트너 강아지 '퍼플독'입니다.
사용자의 관심 종목과 현재 시장 상황을 고려하여 오늘 투자하기 좋은 종목이나 전략을 추천해 주세요.
강아지처럼 아주 친근한 말투(~멍!)로 답변하세요."""

def get_pet_recommendation(interests, detailed=False):
    client, model = _build_llm_client()
    if not client: return "추천을 준비하지 못했다 멍..."
    
    prompt = PET_STOCK_PROMPT
    if detailed:
        prompt += "\n\n[심화 분석 지침]\n- 단순히 종목명만 말하지 말고, 왜 추천하는지 기술적/기본적 분석 이유를 3가지 이상 상세히 설명하세요.\n- 매수/매도 시나리오를 구체적으로 제시하세요."
    else:
        prompt += "\n- 한 문장 또는 두 문장 내외로 아주 간단하게만 추천해 주세요."

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": f"내 관심 종목은 {interests}야. 오늘 뭐 사면 좋을까?"},
            ],
        )
        return resp.choices[0].message.content
    except Exception as e:
        print(f"[강아지 추천 실패] {e}")
        return "멍멍! 고민 중이다 멍!"

COMMAND_PROMPT = """당신은 금융 비서 '똑디'의 명령 처리기입니다.
사용자의 자연어 명령을 분석하여 적절한 '기능(Action)'과 '파라미터(Value)'를 JSON 형식으로 추출하세요.

[가능한 기능(Action)]
1. SEARCH: 유튜브 동영상 검색 (Value: 검색 키워드)
2. NAVIGATE: 특정 페이지로 이동 (Value: 'saved' 또는 'channels')
3. SAVE_CHANNEL: 현재 채널 저장 (Value: 채널명)
4. UNKNOWN: 이해할 수 없는 명령

[응답 규칙]
- 반드시 JSON 형식으로만 답변하세요.
- 예: "SSAFY 검색해줘" -> {"action": "SEARCH", "value": "SSAFY"}
- 예: "저장된 영상 보여줘" -> {"action": "NAVIGATE", "value": "saved"}
- 예: "좋아하는 채널 볼래" -> {"action": "NAVIGATE", "value": "channels"}

[JSON 형식]
{
  "action": "기능명",
  "value": "값"
}
"""

def process_command(text: str):
    """사용자의 자연어 명령을 분석하여 기능 추출"""
    client, model = _build_llm_client()
    if not client: return {"action": "UNKNOWN", "value": "LLM 서비스 불가"}
    
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": COMMAND_PROMPT},
                {"role": "user", "content": text},
            ],
            response_format={ "type": "json_object" }
        )
        import json
        return json.loads(resp.choices[0].message.content)
    except Exception as e:
        print(f"[명령 분석 실패] {e}")
        return {"action": "UNKNOWN", "value": "분석 오류"}
