"""주식 상세 페이지용 토스증권 종목정보/상하한가 조회.

OAuth2 토큰 발급/캐싱은 recommend/market_data.py의 _get_toss_token()을 그대로 재사용한다(중복
구현 안 함, recommend 앱 코드는 import만 하고 수정하지 않는다). 토스는 국내 종목(6자리 코드)만
지원하므로 해외 종목/토큰 미설정 시 빈 dict를 반환해 호출부가 항상 안전하게 병합할 수 있게 한다.
"""
import requests
from django.conf import settings
from django.core.cache import cache

_TOSS_CACHE_TTL = 300


def _cache_key(*parts):
    return ':'.join(str(part).replace(':', '_') for part in parts)


def _get_toss_token():
    # recommend.market_data가 etf.views를 import하므로, 모듈 최상단에서 import하면 순환참조가
    # 발생한다 — 호출 시점에 지연 import해 회피한다.
    from recommend.market_data import _get_toss_token as _impl
    return _impl()


def get_stock_info(symbol_code):
    """symbol_code: 6자리 국내 종목코드(예: '005930'). 해외 종목은 호출하지 않는다."""
    cache_key = _cache_key('etf', 'toss-stock-info', symbol_code)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    token = _get_toss_token()
    if not token:
        return {}

    try:
        resp = requests.get(
            f'{settings.TOSS_API_BASE_URL}/api/v1/stocks',
            params={'symbols': symbol_code},
            headers={'Authorization': f'Bearer {token}'},
            timeout=5,
        )
        resp.raise_for_status()
        results = resp.json().get('result') or []
        data = results[0] if results else {}
        cache.set(cache_key, data, _TOSS_CACHE_TTL)
        return data
    except Exception as exc:
        print(f'Toss Stock Info Error for {symbol_code}: {exc}')
        return {}


def get_price_limits(symbol_code):
    """symbol_code: 6자리 국내 종목코드. 상한가/하한가(국내 종목 전용)."""
    cache_key = _cache_key('etf', 'toss-price-limits', symbol_code)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    token = _get_toss_token()
    if not token:
        return {}

    try:
        resp = requests.get(
            f'{settings.TOSS_API_BASE_URL}/api/v1/price-limits',
            params={'symbol': symbol_code},
            headers={'Authorization': f'Bearer {token}'},
            timeout=5,
        )
        resp.raise_for_status()
        data = resp.json().get('result') or {}
        cache.set(cache_key, data, _TOSS_CACHE_TTL)
        return data
    except Exception as exc:
        print(f'Toss Price Limits Error for {symbol_code}: {exc}')
        return {}
