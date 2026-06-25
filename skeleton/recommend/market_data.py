"""처방전(prescription)용 시세/종목 조회.

티커 해석은 LLM을 쓰지 않는다 — etf 앱이 이미 갖고 있는 비-LLM 자원(국내 종목 마스터 파일
캐시, Yahoo 검색)을 그대로 재사용하고, 그 결과를 ``TickerSymbolCache``에 저장해 같은 종목명을
다시 해석할 필요가 없게 한다. 시세 자체는 토스증권 API(키 설정 시) → Naver/Yahoo(``etf`` 앱
기존 함수, 키 미설정 시 폴백) 순으로 조회한다.
"""
import time

import requests
from django.conf import settings

from etf.views import _search_korean_stock_master, _yahoo_search, get_yahoo_price, get_naver_prices

from .models import TickerSymbolCache

_toss_token = None
_toss_token_expires_at = 0


def resolve_symbol(item_name):
    """종목명 -> (ticker, market) 해석. 캐시 우선, 없으면 마스터파일/Yahoo 검색 후 캐시 저장."""
    cached = TickerSymbolCache.objects.filter(item_name=item_name).first()
    if cached is not None:
        return cached.ticker or None, cached.market or None

    ticker, market = None, ''
    kr_matches = _search_korean_stock_master(item_name, limit=1)
    if kr_matches:
        ticker, market = kr_matches[0]['ticker'], 'KR'
    else:
        us_matches = _yahoo_search(item_name, limit=1)
        if us_matches:
            ticker, market = us_matches[0].get('ticker'), 'US'

    TickerSymbolCache.objects.update_or_create(
        item_name=item_name, defaults={'ticker': ticker or '', 'market': market},
    )
    return ticker, market or None


def _get_toss_token():
    global _toss_token, _toss_token_expires_at
    if not settings.TOSS_CLIENT_ID or not settings.TOSS_CLIENT_SECRET:
        return None
    if _toss_token and time.time() < _toss_token_expires_at:
        return _toss_token

    try:
        resp = requests.post(
            f'{settings.TOSS_API_BASE_URL}/oauth2/token',
            data={
                'grant_type': 'client_credentials',
                'client_id': settings.TOSS_CLIENT_ID,
                'client_secret': settings.TOSS_CLIENT_SECRET,
            },
            timeout=5,
        )
        resp.raise_for_status()
        data = resp.json()
        _toss_token = data['access_token']
        _toss_token_expires_at = time.time() + data.get('expires_in', 86400) - 60
        return _toss_token
    except Exception as exc:  # noqa: BLE001 — 토큰 발급 실패는 폴백으로 처리
        print(f'[토스 API 토큰 발급 실패] {exc}')
        return None


def _get_toss_price(ticker):
    token = _get_toss_token()
    if not token:
        return None
    try:
        resp = requests.get(
            f'{settings.TOSS_API_BASE_URL}/api/v1/prices',
            params={'symbols': ticker},
            headers={'Authorization': f'Bearer {token}'},
            timeout=5,
        )
        resp.raise_for_status()
        result = resp.json().get('result') or []
        if not result:
            return None
        item = result[0]
        return {
            'price': float(item['lastPrice']),
            'currency': item.get('currency', ''),
            'short_name': ticker,
        }
    except Exception as exc:  # noqa: BLE001 — 외부 API 실패는 안전하게 폴백
        print(f'[토스 API 시세 조회 실패] {exc}')
        return None


def get_price_for_holding(item_name, market):
    """보유 종목명 기준 현재가 조회. 토스(키 있을 때) -> Naver/Yahoo(etf 앱 기존 함수) 순."""
    ticker, resolved_market = resolve_symbol(item_name)
    if not ticker:
        return None
    market = market or resolved_market

    toss_price = _get_toss_price(ticker)
    if toss_price is not None:
        return toss_price

    if market == 'KR':
        prices = get_naver_prices([ticker])
        return prices.get(ticker)
    return get_yahoo_price(ticker)
