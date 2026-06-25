"""주식 상세 페이지용 종목 관련 뉴스 — community/llm.py의 순수 정규화 헬퍼만 재사용한다(LLM
호출과 무관, community/llm.py는 수정하지 않는다).
"""
import requests
from django.conf import settings
from django.core.cache import cache

from community.llm import _normalize_naver_news

_NEWS_CACHE_TTL = 300


def get_stock_news(name, limit=3):
    cache_key = f'etf:news:{name}'
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    client_id = settings.NAVER_CLIENT_ID
    client_secret = settings.NAVER_CLIENT_SECRET
    if not client_id or not client_secret:
        return []

    try:
        resp = requests.get(
            'https://openapi.naver.com/v1/search/news.json',
            headers={'X-Naver-Client-Id': client_id, 'X-Naver-Client-Secret': client_secret},
            params={'query': name, 'display': limit, 'start': 1, 'sort': 'date'},
            timeout=5,
        )
        resp.raise_for_status()
        raw_items = resp.json().get('items', [])
    except Exception as exc:
        print(f'[종목 뉴스 검색 실패: {name}] {exc}')
        return []

    articles = []
    for raw_item in raw_items:
        article = _normalize_naver_news(raw_item)
        if article:
            articles.append(article)
        if len(articles) >= limit:
            break

    cache.set(cache_key, articles, _NEWS_CACHE_TTL)
    return articles
