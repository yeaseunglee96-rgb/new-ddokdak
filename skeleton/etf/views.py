import json
import random
import re
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import requests
import yfinance as yf
from django.core.cache import cache
from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response

from assets.models import Asset

from .news import get_stock_news
from .toss_info import get_price_limits, get_stock_info


FEATURED_ETF_LIST = [
    {'name': 'TIGER 미국S&P500', 'ticker': '360750.KS', 'category': '지수(S&P500)', 'base_price': 28100},
    {'name': 'ACE 미국나스닥100', 'ticker': '367380.KS', 'category': '지수(Nasdaq)', 'base_price': 38000},
    {'name': 'KODEX 200', 'ticker': '069500.KS', 'category': '국내지수', 'base_price': 34500},
    {'name': 'KODEX 레버리지', 'ticker': '122630.KS', 'category': '국내지수(2X)', 'base_price': 18500},
    {'name': 'TIGER 미국필라델피아반도체나스닥', 'ticker': '381180.KS', 'category': '테마(반도체)', 'base_price': 24000},
    {'name': 'KODEX 미국반도체MV', 'ticker': '453810.KS', 'category': '테마(반도체)', 'base_price': 22000},
    {'name': 'TIGER 미국테크TOP10 INDXX', 'ticker': '381170.KS', 'category': '테마(빅테크)', 'base_price': 21000},
    {'name': 'KODEX 미국FANG플러스(H)', 'ticker': '314250.KS', 'category': '테마(빅테크)', 'base_price': 35000},
    {'name': 'SOL 미국배당다우존스', 'ticker': '446720.KS', 'category': '배당(SCHD)', 'base_price': 11500},
    {'name': 'TIGER 미국배당다우존스', 'ticker': '458730.KS', 'category': '배당(SCHD)', 'base_price': 12100},
    {'name': 'KODEX 미국배당프리미엄액티브', 'ticker': '453830.KS', 'category': '배당(인컴)', 'base_price': 10500},
    {'name': 'KODEX 200미국채혼합', 'ticker': '284430.KS', 'category': '안전자산(혼합)', 'base_price': 11000},
    {'name': 'ACE KRX금현물', 'ticker': '411060.KS', 'category': '원자재(금)', 'base_price': 15000},
    {'name': 'KODEX 미국달러선물', 'ticker': '261240.KS', 'category': '환율(달러)', 'base_price': 13000},
    {'name': 'TIGER 단기채권액티브', 'ticker': '272580.KS', 'category': '안전자산(채권)', 'base_price': 52000},
    {'name': 'TIGER 차이나전기차', 'ticker': '371460.KS', 'category': '해외테마', 'base_price': 8500},
    {'name': 'TIGER 미국나스닥바이오', 'ticker': '203780.KS', 'category': '해외테마(바이오)', 'base_price': 12500},
]

YAHOO_HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'
    )
}
PRICE_CACHE_TTL = 60
SEARCH_CACHE_TTL = 300
KOREAN_SEARCH_CACHE_TTL = 300
HISTORY_CACHE_TTL = 300
LIST_RESPONSE_CACHE_TTL = 30
DETAIL_RESPONSE_CACHE_TTL = 300
MAX_PRICE_WORKERS = 20
KOREAN_STOCK_MASTER_PATH = Path(__file__).resolve().parent.parent / 'data' / 'korean_stocks.json'
NAVER_PRICE_CHUNK_SIZE = 80
OVERVIEW_CACHE_TTL = 60
US_TOP_MARKET_CAP_LIST = [
    {'name': 'NVIDIA', 'ticker': 'NVDA', 'category': '미국주식'},
    {'name': 'Microsoft', 'ticker': 'MSFT', 'category': '미국주식'},
    {'name': 'Apple', 'ticker': 'AAPL', 'category': '미국주식'},
]
GLOBAL_INDEX_LIST = [
    {'name': '나스닥', 'ticker': '^IXIC', 'category': '미국지수'},
    {'name': 'S&P 500', 'ticker': '^GSPC', 'category': '미국지수'},
    {'name': '다우존스', 'ticker': '^DJI', 'category': '미국지수'},
]

KOREAN_STOCK_LIST = [
    {'name': '삼성전자', 'ticker': '005930.KS', 'category': '국내주식'},
    {'name': '삼성전자우', 'ticker': '005935.KS', 'category': '국내주식'},
    {'name': '삼성SDI', 'ticker': '006400.KS', 'category': '국내주식'},
    {'name': '삼성SDI우', 'ticker': '006405.KS', 'category': '국내주식'},
    {'name': '삼성바이오로직스', 'ticker': '207940.KS', 'category': '국내주식'},
    {'name': '삼성물산', 'ticker': '028260.KS', 'category': '국내주식'},
    {'name': '삼성물산우B', 'ticker': '02826K.KS', 'category': '국내주식'},
    {'name': '삼성생명', 'ticker': '032830.KS', 'category': '국내주식'},
    {'name': '삼성화재', 'ticker': '000810.KS', 'category': '국내주식'},
    {'name': '삼성화재우', 'ticker': '000815.KS', 'category': '국내주식'},
    {'name': '삼성전기', 'ticker': '009150.KS', 'category': '국내주식'},
    {'name': '삼성전기우', 'ticker': '009155.KS', 'category': '국내주식'},
    {'name': '삼성중공업', 'ticker': '010140.KS', 'category': '국내주식'},
    {'name': '삼성중공우', 'ticker': '010145.KS', 'category': '국내주식'},
    {'name': '삼성증권', 'ticker': '016360.KS', 'category': '국내주식'},
    {'name': '제일기획', 'ticker': '030000.KS', 'category': '국내주식', 'aliases': ['삼성 제일기획']},
    {'name': '에스원', 'ticker': '012750.KS', 'category': '국내주식', 'aliases': ['삼성 에스원']},
    {'name': '호텔신라', 'ticker': '008770.KS', 'category': '국내주식', 'aliases': ['삼성 호텔신라']},
    {'name': '호텔신라우', 'ticker': '008775.KS', 'category': '국내주식', 'aliases': ['삼성 호텔신라우']},
    {'name': '멀티캠퍼스', 'ticker': '067280.KQ', 'category': '국내주식', 'aliases': ['삼성 멀티캠퍼스']},
    {'name': '한화', 'ticker': '000880.KS', 'category': '국내주식'},
    {'name': '한화우', 'ticker': '000885.KS', 'category': '국내주식'},
    {'name': '한화3우B', 'ticker': '00088K.KS', 'category': '국내주식'},
    {'name': '한화솔루션', 'ticker': '009830.KS', 'category': '국내주식'},
    {'name': '한화솔루션우', 'ticker': '009835.KS', 'category': '국내주식'},
    {'name': '한화에어로스페이스', 'ticker': '012450.KS', 'category': '국내주식'},
    {'name': '한화시스템', 'ticker': '272210.KS', 'category': '국내주식'},
    {'name': '한화오션', 'ticker': '042660.KS', 'category': '국내주식'},
    {'name': '한화생명', 'ticker': '088350.KS', 'category': '국내주식'},
    {'name': '한화투자증권', 'ticker': '003530.KS', 'category': '국내주식'},
    {'name': '한화투자증권우', 'ticker': '003535.KS', 'category': '국내주식'},
    {'name': '한화손해보험', 'ticker': '000370.KS', 'category': '국내주식'},
    {'name': '한화엔진', 'ticker': '082740.KS', 'category': '국내주식'},
    {'name': '한화갤러리아', 'ticker': '452260.KS', 'category': '국내주식'},
    {'name': '한화갤러리아우', 'ticker': '45226K.KS', 'category': '국내주식'},
    {'name': '한화리츠', 'ticker': '451800.KS', 'category': '국내리츠'},
    {'name': 'SK하이닉스', 'ticker': '000660.KS', 'category': '국내주식', 'aliases': ['하이닉스']},
    {'name': '현대차', 'ticker': '005380.KS', 'category': '국내주식', 'aliases': ['현대자동차']},
    {'name': '기아', 'ticker': '000270.KS', 'category': '국내주식'},
    {'name': 'NAVER', 'ticker': '035420.KS', 'category': '국내주식', 'aliases': ['네이버']},
    {'name': '카카오', 'ticker': '035720.KS', 'category': '국내주식'},
    {'name': 'LG에너지솔루션', 'ticker': '373220.KS', 'category': '국내주식'},
    {'name': 'LG화학', 'ticker': '051910.KS', 'category': '국내주식'},
    {'name': 'POSCO홀딩스', 'ticker': '005490.KS', 'category': '국내주식', 'aliases': ['포스코']},
]


def _normalize_yahoo_symbol(symbol):
    symbol = (symbol or '').strip().upper()
    if symbol.isdigit() and len(symbol) == 6:
        return f'{symbol}.KS'
    if re.fullmatch(r'[0-9A-Z]{6}', symbol) and not symbol.endswith(('.KS', '.KQ')):
        return f'{symbol}.KS'
    return symbol


def _is_korean_symbol(symbol):
    return bool(re.fullmatch(r'[0-9A-Z]{6}\.(KS|KQ)', _normalize_yahoo_symbol(symbol)))


def _korean_symbol_code(symbol):
    return _normalize_yahoo_symbol(symbol).split('.')[0]


def _normalize_search_text(text):
    return re.sub(r'\s+', '', (text or '').strip().lower())


def _float_or_zero(value):
    try:
        if value is None:
            return 0
        return float(value)
    except (TypeError, ValueError):
        return 0


def _get_featured_item(ticker_symbol):
    normalized = _normalize_yahoo_symbol(ticker_symbol)
    return next((item for item in FEATURED_ETF_LIST if item['ticker'].upper() == normalized), None)


def _cache_key(*parts):
    return ':'.join(str(part).replace(':', '_') for part in parts)


def _yahoo_search(query, limit=5):
    cache_key = _cache_key('etf', 'search', query.lower(), limit)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        response = requests.get(
            'https://query2.finance.yahoo.com/v1/finance/search',
            params={'q': query, 'quotes_count': limit, 'news_count': 0},
            headers=YAHOO_HEADERS,
            timeout=4,
        )
        response.raise_for_status()
        quotes = response.json().get('quotes', [])
        results = []
        for item in quotes:
            symbol = item.get('symbol')
            if not symbol:
                continue
            results.append({
                'name': item.get('shortname') or item.get('longname') or symbol,
                'ticker': symbol,
                'category': item.get('quoteType') or 'Yahoo Finance',
            })
        cache.set(cache_key, results, SEARCH_CACHE_TTL)
        return results
    except Exception as exc:
        print(f'Yahoo Search Error for {query}: {exc}')
        return []


def _load_korean_stock_master():
    cache_key = _cache_key('etf', 'korean-stock-master')
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        stocks = json.loads(KOREAN_STOCK_MASTER_PATH.read_text(encoding='utf-8'))
    except Exception as exc:
        print(f'Korean Stock Master Load Error: {exc}')
        stocks = []

    cache.set(cache_key, stocks, None)
    return stocks


def _search_korean_stock_master(query, limit=60):
    normalized_query = _normalize_search_text(query)
    if not normalized_query:
        return []

    matches = []
    seen = set()
    for item in _load_korean_stock_master():
        searchable_values = [item.get('name', ''), item.get('code', ''), item.get('ticker', '').split('.')[0]]
        normalized_values = [_normalize_search_text(value) for value in searchable_values]
        if not any(normalized_query in value for value in normalized_values):
            continue

        symbol = _normalize_yahoo_symbol(item.get('ticker'))
        if not symbol or symbol in seen:
            continue

        seen.add(symbol)
        matches.append({
            'name': item.get('name') or symbol,
            'ticker': symbol,
            'category': item.get('category') or '국내주식',
        })
        if len(matches) >= limit:
            break

    return matches


def _market_suffix(type_code):
    type_code = (type_code or '').upper()
    if type_code == 'KOSDAQ':
        return 'KQ'
    return 'KS'


def _naver_korean_stock_search(query, limit=30):
    cache_key = _cache_key('etf', 'naver-stock-search', query.lower(), limit)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        response = requests.get(
            'https://m.stock.naver.com/front-api/search/autoComplete',
            params={'query': query, 'target': 'stock'},
            headers={
                **YAHOO_HEADERS,
                'Referer': 'https://m.stock.naver.com/',
            },
            timeout=2,
        )
        response.raise_for_status()
        items = response.json().get('result', {}).get('items', [])
        results = []
        seen = set()

        for item in items:
            if item.get('nationCode') != 'KOR':
                continue
            code = item.get('reutersCode') or item.get('code')
            name = item.get('name')
            if not code or not name:
                continue

            symbol = f'{code}.{_market_suffix(item.get("typeCode"))}'
            if symbol in seen:
                continue

            seen.add(symbol)
            results.append({
                'name': name,
                'ticker': symbol,
                'category': item.get('typeName') or '국내주식',
            })
            if len(results) >= limit:
                break

        cache.set(cache_key, results, KOREAN_SEARCH_CACHE_TTL)
        return results
    except Exception as exc:
        print(f'Naver Korean Stock Search Error for {query}: {exc}')
        return []


def _search_korean_stocks(query, limit=30):
    normalized_query = _normalize_search_text(query)
    if not normalized_query:
        return []

    matches = []
    seen = set()
    for item in KOREAN_STOCK_LIST:
        searchable_values = [item['name'], item['ticker'].split('.')[0], *item.get('aliases', [])]
        normalized_values = [_normalize_search_text(value) for value in searchable_values]
        if not any(normalized_query in value for value in normalized_values):
            continue

        symbol = _normalize_yahoo_symbol(item['ticker'])
        if symbol in seen:
            continue

        seen.add(symbol)
        matches.append({
            'name': item['name'],
            'ticker': symbol,
            'category': item.get('category', '국내주식'),
        })
        if len(matches) >= limit:
            break

    return matches


def get_yahoo_price(ticker_symbol, use_fallback=True):
    symbol = _normalize_yahoo_symbol(ticker_symbol)
    cache_key = _cache_key('etf', 'price', symbol)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    fallback = {
        'price': 0,
        'change': 0,
        'change_percent': 0,
        'currency': '',
        'short_name': symbol,
    }

    try:
        response = requests.get(
            f'https://query2.finance.yahoo.com/v8/finance/chart/{symbol}',
            params={'range': '5d', 'interval': '1d'},
            headers=YAHOO_HEADERS,
            timeout=2.5,
        )
        response.raise_for_status()
        result = response.json()['chart']['result'][0]
        meta = result.get('meta', {})
        quote = (result.get('indicators', {}).get('quote') or [{}])[0]
        closes = [value for value in quote.get('close', []) if value is not None]

        price = _float_or_zero(meta.get('regularMarketPrice')) or _float_or_zero(closes[-1] if closes else 0)
        previous = _float_or_zero(meta.get('chartPreviousClose'))
        if not previous and len(closes) >= 2:
            previous = _float_or_zero(closes[-2])

        change = price - previous if price and previous else 0
        change_percent = (change / previous * 100) if previous else 0
        data = {
            'price': price,
            'change': change,
            'change_percent': change_percent,
            'currency': meta.get('currency') or '',
            'short_name': meta.get('shortName') or meta.get('symbol') or symbol,
        }
        cache.set(cache_key, data, PRICE_CACHE_TTL)
        return data
    except Exception as exc:
        print(f'Yahoo Chart Error for {symbol}: {exc}')

    if use_fallback:
        try:
            hist = yf.Ticker(symbol).history(period='5d')
            if not hist.empty:
                closes = hist['Close'].dropna().tolist()
                price = _float_or_zero(closes[-1])
                previous = _float_or_zero(closes[-2] if len(closes) > 1 else 0)
                change = price - previous if previous else 0
                data = {
                    **fallback,
                    'price': price,
                    'change': change,
                    'change_percent': (change / previous * 100) if previous else 0,
                }
                cache.set(cache_key, data, PRICE_CACHE_TTL)
                return data
        except Exception as exc:
            print(f'yfinance Fallback Error for {symbol}: {exc}')

    return fallback


def _signed_naver_value(value, reference_flag):
    number = _float_or_zero(value)
    flag = str(reference_flag or '')
    if flag in {'4', '5'}:
        return -abs(number)
    if flag == '3':
        return 0
    return number


def get_naver_indices():
    cache_key = _cache_key('etf', 'naver-indices')
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    labels = {
        'KOSPI': '코스피',
        'KOSDAQ': '코스닥',
    }
    try:
        response = requests.get(
            'https://polling.finance.naver.com/api/realtime',
            params={'query': 'SERVICE_INDEX:KOSPI,KOSDAQ'},
            headers={
                **YAHOO_HEADERS,
                'Referer': 'https://finance.naver.com/',
            },
            timeout=2.5,
        )
        response.raise_for_status()
        payload = response.json()
        areas = payload.get('result', {}).get('areas', [])
        results = []

        for area in areas:
            if area.get('name') != 'SERVICE_INDEX':
                continue
            for item in area.get('datas', []):
                code = item.get('cd')
                reference_flag = item.get('rf')
                results.append({
                    'name': labels.get(code, code),
                    'ticker': code,
                    'category': '국내지수',
                    'price': _float_or_zero(item.get('nv')) / 100,
                    'change': _signed_naver_value(item.get('cv'), reference_flag) / 100,
                    'change_percent': _signed_naver_value(item.get('cr'), reference_flag),
                    'currency': 'KRW',
                    'is_realtime': True,
                })

        cache.set(cache_key, results, PRICE_CACHE_TTL)
        return results
    except Exception as exc:
        print(f'Naver Index Error: {exc}')
        return []


def get_naver_prices(ticker_symbols):
    normalized_symbols = [_normalize_yahoo_symbol(symbol) for symbol in ticker_symbols]
    korean_symbols = [symbol for symbol in normalized_symbols if _is_korean_symbol(symbol)]
    results = {}
    missing_symbols = []

    for symbol in korean_symbols:
        cached = cache.get(_cache_key('etf', 'price', symbol))
        if cached is None:
            missing_symbols.append(symbol)
        else:
            results[symbol] = cached

    for i in range(0, len(missing_symbols), NAVER_PRICE_CHUNK_SIZE):
        chunk = missing_symbols[i:i + NAVER_PRICE_CHUNK_SIZE]
        code_to_symbol = {_korean_symbol_code(symbol): symbol for symbol in chunk}

        try:
            response = requests.get(
                'https://polling.finance.naver.com/api/realtime',
                params={'query': f'SERVICE_ITEM:{",".join(code_to_symbol.keys())}'},
                headers={
                    **YAHOO_HEADERS,
                    'Referer': 'https://finance.naver.com/',
                },
                timeout=2.5,
            )
            response.raise_for_status()
            payload = response.json()
            areas = payload.get('result', {}).get('areas', [])
            datas = []
            for area in areas:
                if area.get('name') == 'SERVICE_ITEM':
                    datas.extend(area.get('datas', []))

            for item in datas:
                code = item.get('cd')
                symbol = code_to_symbol.get(code)
                if not symbol:
                    continue

                reference_flag = item.get('rf')
                change = _signed_naver_value(item.get('cv'), reference_flag)
                change_percent = _signed_naver_value(item.get('cr'), reference_flag)
                data = {
                    'price': _float_or_zero(item.get('nv')),
                    'change': change,
                    'change_percent': change_percent,
                    'currency': 'KRW',
                    'short_name': item.get('nm') or symbol,
                }
                if data['price'] > 0:
                    cache.set(_cache_key('etf', 'price', symbol), data, PRICE_CACHE_TTL)
                    results[symbol] = data
        except Exception as exc:
            print(f'Naver Price Error for {chunk[:3]}...: {exc}')

    return results


def _build_priced_results(items):
    price_map = get_yahoo_prices([item['ticker'] for item in items])
    results = []
    for item in items:
        symbol = _normalize_yahoo_symbol(item['ticker'])
        price_data = price_map.get(symbol, {})
        results.append({
            **item,
            'ticker': symbol,
            'price': price_data.get('price', 0),
            'change': price_data.get('change', 0),
            'change_percent': price_data.get('change_percent', 0),
            'currency': price_data.get('currency', ''),
            'is_realtime': price_data.get('price', 0) > 0,
        })
    return results


def get_yahoo_prices(ticker_symbols):
    normalized_symbols = [_normalize_yahoo_symbol(symbol) for symbol in ticker_symbols]
    results = get_naver_prices(normalized_symbols)
    missing_symbols = []

    for symbol in normalized_symbols:
        if symbol in results:
            continue

        cached = cache.get(_cache_key('etf', 'price', symbol))
        if cached is None:
            missing_symbols.append(symbol)
        else:
            results[symbol] = cached

    if missing_symbols:
        with ThreadPoolExecutor(max_workers=min(MAX_PRICE_WORKERS, len(missing_symbols))) as executor:
            future_to_symbol = {executor.submit(get_yahoo_price, symbol, False): symbol for symbol in missing_symbols}
            for future in as_completed(future_to_symbol):
                symbol = future_to_symbol[future]
                try:
                    results[symbol] = future.result()
                except Exception as exc:
                    print(f'Yahoo Parallel Price Error for {symbol}: {exc}')
                    results[symbol] = {
                        'price': 0,
                        'change': 0,
                        'change_percent': 0,
                        'currency': '',
                        'short_name': symbol,
                    }

    return results


_HISTORY_META_FIELDS = (
    'longName', 'fullExchangeName', 'fiftyTwoWeekHigh', 'fiftyTwoWeekLow',
    'regularMarketDayHigh', 'regularMarketDayLow', 'regularMarketVolume', 'chartPreviousClose',
)


def get_yahoo_history(ticker_symbol, range_value='1mo', interval='1d'):
    symbol = _normalize_yahoo_symbol(ticker_symbol)
    cache_key = _cache_key('etf', 'history', symbol, range_value, interval)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        response = requests.get(
            f'https://query2.finance.yahoo.com/v8/finance/chart/{symbol}',
            params={'range': range_value, 'interval': interval},
            headers=YAHOO_HEADERS,
            timeout=5,
        )
        response.raise_for_status()
        result = response.json()['chart']['result'][0]
        meta = result.get('meta', {})
        timestamps = result.get('timestamp') or []
        quote = (result.get('indicators', {}).get('quote') or [{}])[0]
        opens = quote.get('open') or []
        highs = quote.get('high') or []
        lows = quote.get('low') or []
        closes = quote.get('close') or []
        volumes = quote.get('volume') or []

        labels, values, ohlc = [], [], []
        for i, ts in enumerate(timestamps):
            close = closes[i] if i < len(closes) else None
            if close is None:
                continue
            labels.append(datetime.fromtimestamp(ts).strftime('%m-%d'))
            values.append(float(close))
            open_ = opens[i] if i < len(opens) else None
            high = highs[i] if i < len(highs) else None
            low = lows[i] if i < len(lows) else None
            volume = volumes[i] if i < len(volumes) else None
            if open_ is not None and high is not None and low is not None:
                ohlc.append({
                    't': ts * 1000,
                    'o': float(open_), 'h': float(high), 'l': float(low), 'c': float(close),
                    'v': float(volume) if volume is not None else None,
                })

        if values:
            data = {
                'labels': labels,
                'values': values,
                'ohlc': ohlc,
                'currency': meta.get('currency') or '',
                'meta': {field: meta[field] for field in _HISTORY_META_FIELDS if field in meta},
            }
            cache.set(cache_key, data, HISTORY_CACHE_TTL)
            return data
    except Exception as exc:
        print(f'Yahoo History Error for {symbol}: {exc}')

    try:
        hist = yf.Ticker(symbol).history(period=range_value)
        if not hist.empty:
            timestamps = (hist.index.astype('int64') // 1_000_000).tolist()
            data = {
                'labels': hist.index.strftime('%m-%d').tolist(),
                'values': [float(v) for v in hist['Close'].tolist()],
                'ohlc': [
                    # v == v 는 NaN 배제(NaN != NaN)용 — math/pandas import 없이 처리
                    {'t': t, 'o': float(o), 'h': float(h), 'l': float(low), 'c': float(c), 'v': float(v) if v == v else None}
                    for t, o, h, low, c, v in zip(
                        timestamps, hist['Open'], hist['High'], hist['Low'], hist['Close'], hist['Volume'],
                    )
                ],
                'currency': '',
                'meta': {},
            }
            cache.set(cache_key, data, HISTORY_CACHE_TTL)
            return data
    except Exception as exc:
        print(f'yfinance History Fallback Error for {symbol}: {exc}')

    return {'labels': [], 'values': [], 'ohlc': [], 'currency': '', 'meta': {}}


def _build_list_item(item, *, is_realtime=True):
    price_data = get_yahoo_price(item['ticker'])
    if price_data['price'] <= 0:
        return {
            **item, 'price': item.get('base_price', 0), 'change': 0, 'change_percent': 0,
            'currency': price_data.get('currency', ''), 'is_realtime': False,
        }

    return {
        **item,
        'ticker': _normalize_yahoo_symbol(item['ticker']),
        'price': price_data['price'],
        'change': price_data['change'],
        'change_percent': price_data['change_percent'],
        'currency': price_data.get('currency', ''),
        'is_realtime': is_realtime,
    }


def _build_list_items(items, *, realtime_limit=None):
    if realtime_limit is None:
        realtime_limit = len(items)

    realtime_items = list(items[:realtime_limit])
    price_map = get_yahoo_prices([item['ticker'] for item in realtime_items]) if realtime_items else {}
    list_items = []

    for item in items:
        if item in realtime_items:
            symbol = _normalize_yahoo_symbol(item['ticker'])
            price_data = price_map.get(symbol, {})
            if price_data.get('price', 0) > 0:
                list_items.append({
                    **item,
                    'ticker': symbol,
                    'price': price_data['price'],
                    'change': price_data['change'],
                    'change_percent': price_data['change_percent'],
                    'currency': price_data.get('currency', ''),
                    'is_realtime': True,
                })
                continue

            list_items.append({
                **item,
                'price': item.get('base_price', 0),
                'change': 0,
                'change_percent': 0,
                'currency': price_data.get('currency', ''),
                'is_realtime': False,
            })
            continue

        v_change = random.choice([-1, 1]) * random.randint(50, 400)
        v_percent = (v_change / item['base_price']) * 100
        list_items.append({
            **item,
            'price': item['base_price'],
            'change': v_change,
            'change_percent': v_percent,
            'currency': '',
            'is_realtime': False,
        })

    return list_items


def _attach_prices_to_results(results, *, keep_unpriced=False, price_limit=None):
    price_results = results[:price_limit] if price_limit else results
    priced_symbols = {_normalize_yahoo_symbol(result['ticker']) for result in price_results}
    price_map = get_yahoo_prices([result['ticker'] for result in price_results])
    priced_results = []

    for result in results:
        symbol = _normalize_yahoo_symbol(result['ticker'])
        price_data = price_map.get(symbol, {})
        if price_data.get('price', 0) <= 0:
            if keep_unpriced:
                priced_results.append({
                    **result,
                    'ticker': symbol,
                    'price': 0,
                    'change': 0,
                    'change_percent': 0,
                    'currency': price_data.get('currency', ''),
                    'is_realtime': symbol in priced_symbols and price_data.get('price', 0) > 0,
                })
            continue

        priced_results.append({
            **result,
            'ticker': symbol,
            'price': price_data['price'],
            'change': price_data['change'],
            'change_percent': price_data['change_percent'],
            'currency': price_data.get('currency', ''),
            'is_realtime': True,
        })

    return priced_results


def index(request):
    """Original template-based ETF list view."""
    query = request.GET.get('q', '').strip()
    etf_data = [_build_list_item(item, is_realtime=False) for item in FEATURED_ETF_LIST[:5]]
    context = {'etfs': etf_data, 'query': query}
    return render(request, 'etf/index.html', context)


def detail(request, ticker_symbol):
    """Original template-based ETF detail view."""
    symbol = _normalize_yahoo_symbol(ticker_symbol)
    try:
        chart_data = get_yahoo_history(symbol)
        last_price = chart_data['values'][-1] if chart_data['values'] else 0
        etf_info = _get_featured_item(symbol)
        display_name = etf_info['name'] if etf_info else symbol
        context = {
            'etf': {'name': display_name, 'ticker': symbol},
            'current_price': last_price,
            'ai_analysis': None,
            'chart_data': chart_data,
        }
        return render(request, 'etf/detail.html', context)
    except Exception:
        return render(request, 'community/404.html', status=404)


@api_view(['GET'])
def api_market_overview(request):
    """Market indices and top market-cap snapshots for the ETF landing page."""
    cache_key = _cache_key('etf', 'market-overview')
    cached = cache.get(cache_key)
    if cached is not None:
        return Response(cached)

    domestic_indices = get_naver_indices()
    global_indices = _build_priced_results(GLOBAL_INDEX_LIST)
    indices = domestic_indices + global_indices

    korean_top = _build_priced_results(_load_korean_stock_master()[:3])
    us_top = _build_priced_results(US_TOP_MARKET_CAP_LIST)

    response_data = {
        'indices': indices,
        'top_market_cap': {
            'korea': korean_top,
            'usa': us_top,
        },
    }
    cache.set(cache_key, response_data, OVERVIEW_CACHE_TTL)
    _trigger_popular_ticker_warm()
    return Response(response_data)


@api_view(['GET'])
def api_etf_list(request):
    """Stock/ETF list and search API backed by Yahoo Finance."""
    query = request.GET.get('q', '').strip()
    response_cache_key = _cache_key('etf', 'list-response', query.lower() or 'featured')
    cached_response = cache.get(response_cache_key)
    if cached_response is not None:
        return Response(cached_response)

    etf_data = []

    if query:
        search_results = _search_korean_stock_master(query)
        if search_results:
            etf_data.extend(_attach_prices_to_results(
                search_results,
                keep_unpriced=True,
            ))

        if not etf_data:
            search_results = _naver_korean_stock_search(query)
            if search_results:
                etf_data.extend(_attach_prices_to_results(
                    search_results,
                    keep_unpriced=True,
                ))

        if not search_results:
            search_results = _search_korean_stocks(query)

        if not etf_data and search_results:
            etf_data.extend(_attach_prices_to_results(
                search_results,
                keep_unpriced=True,
            ))

        if not etf_data:
            search_results = _yahoo_search(query, limit=5)
            etf_data.extend(_attach_prices_to_results(search_results))

        for item in FEATURED_ETF_LIST:
            if query.lower() in item['name'].lower() or query.lower() in item['ticker'].lower():
                if not any(row['ticker'].upper() == item['ticker'].upper() for row in etf_data):
                    etf_data.append(_build_list_item(item))

    if not etf_data:
        etf_data = _build_list_items(FEATURED_ETF_LIST, realtime_limit=8)

    cache.set(response_cache_key, etf_data, LIST_RESPONSE_CACHE_TTL)
    return Response(etf_data)


def _get_related_stocks(symbol, etf_info, limit=5):
    """동일 카테고리(ETF)/동일 시장(개별주식)의 다른 종목 — 실제 업종 분류 데이터가 없어
    섹터 기반 추천은 지어내지 않고, 정직하게 "같은 테마/시장"으로만 묶는다."""
    if etf_info:
        candidates = [
            item for item in FEATURED_ETF_LIST
            if item['category'] == etf_info['category'] and item['ticker'].upper() != symbol.upper()
        ]
        label = '같은 테마의 다른 ETF'
    elif _is_korean_symbol(symbol):
        master = _load_korean_stock_master()
        market = next((item.get('market') for item in master if item['ticker'].upper() == symbol.upper()), None)
        candidates = [
            item for item in master
            if market and item.get('market') == market and item['ticker'].upper() != symbol.upper()
        ]
        label = '이 시장의 주요 종목'
    else:
        candidates = [item for item in US_TOP_MARKET_CAP_LIST if item['ticker'].upper() != symbol.upper()]
        label = '미국 시장의 주요 종목'

    if not candidates:
        return {'label': label, 'items': []}
    return {'label': label, 'items': _build_priced_results(candidates[:limit])}


def _resolve_detail_symbol(raw_input):
    """라우트 파라미터가 한국 종목명(예: '삼성전자')으로 들어와도 비-LLM 마스터 매칭으로 정확한
    티커를 찾는다 — 매칭 실패 시 입력을 그대로 정규화한다(AAPL 같은 해외 티커는 매칭 없음)."""
    for match in _search_korean_stock_master(raw_input, limit=5):
        if raw_input in (match['name'], match['ticker'], match['ticker'].split('.')[0]):
            return match['ticker']
    return _normalize_yahoo_symbol(raw_input)


def _korean_display_name(symbol):
    """국내 종목의 한국어 종목명 — Yahoo의 longName은 영문(예: 'Samsung Electronics Co., Ltd.')
    이라 화면에는 로컬 마스터의 한국어명(예: '삼성전자')을 우선 사용한다."""
    for match in _search_korean_stock_master(_korean_symbol_code(symbol), limit=5):
        if match['ticker'] == symbol:
            return match['name']
    return None


def _is_featured_ticker(symbol):
    """이미 이 앱에서 "주요/인기 종목"으로 큐레이션해 쓰는 목록(ETF 테마, 시가총액 상위)에
    포함되는지 — 별도 추천 로직을 새로 지어내지 않고 기존 큐레이션을 그대로 재사용."""
    if _get_featured_item(symbol):
        return True
    if any(item['ticker'].upper() == symbol.upper() for item in US_TOP_MARKET_CAP_LIST):
        return True
    return any(item['ticker'].upper() == symbol.upper() for item in _load_korean_stock_master()[:3])


def _get_holding(user, display_name):
    """현재 로그인한 사용자 본인의 보유 종목 여부만 조회한다(다른 사용자 정보는 절대 조회하지
    않음) — 캐시되는 공용 데이터(_build_etf_shared_data)와 분리해 매 요청마다 새로 계산한다."""
    if not user.is_authenticated:
        return None
    asset = Asset.objects.filter(
        user=user,
        asset_type__in=[Asset.AssetType.STOCK, Asset.AssetType.ETF, Asset.AssetType.FUND],
        item_name=display_name,
    ).first()
    if not asset:
        return None
    return {
        'item_name': asset.item_name,
        'amount': asset.amount,
        'quantity': float(asset.quantity) if asset.quantity is not None else None,
    }


def _build_etf_shared_data(symbol):
    """종목 상세 데이터 중 사용자와 무관하게 동일한(캐시 가능한) 부분만 빌드한다. 개인 보유
    정보는 절대 포함하지 않는다 — 모든 사용자가 같은 캐시 항목을 공유하기 때문."""
    chart_data = get_yahoo_history(symbol)
    if not chart_data['values']:
        return None
    last_price = chart_data['values'][-1]
    prev_close = chart_data['meta'].get('chartPreviousClose') or (
        chart_data['values'][-2] if len(chart_data['values']) > 1 else last_price
    )
    change_percent = ((last_price - prev_close) / prev_close * 100) if prev_close else 0

    etf_info = _get_featured_item(symbol)
    display_name = (
        etf_info['name'] if etf_info
        else _korean_display_name(symbol) if _is_korean_symbol(symbol)
        else (chart_data['meta'].get('longName') or symbol)
    )
    category = etf_info['category'] if etf_info else '금융 자산'
    is_korean = _is_korean_symbol(symbol)
    korean_code = _korean_symbol_code(symbol) if is_korean else None

    with ThreadPoolExecutor(max_workers=4) as executor:
        future_stock_info = executor.submit(get_stock_info, korean_code) if is_korean else None
        future_price_limits = executor.submit(get_price_limits, korean_code) if is_korean else None
        future_news = executor.submit(get_stock_news, display_name)
        future_related = executor.submit(_get_related_stocks, symbol, etf_info)

        stock_info = future_stock_info.result() if future_stock_info else {}
        price_limits = future_price_limits.result() if future_price_limits else {}
        news = future_news.result()
        related_stocks = future_related.result()

    return {
        'etf': {
            'name': display_name, 'ticker': symbol, 'category': category,
            'currency': chart_data.get('currency') or '',
            'is_featured': _is_featured_ticker(symbol),
        },
        'chart_data': chart_data,
        'current_price': last_price,
        'change_percent': change_percent,
        'stock_info': stock_info,
        'price_limits': price_limits or None,
        'news': news,
        'related_stocks': related_stocks,
    }


def _warm_popular_ticker_cache():
    """인기 종목(ETF 테마/시가총액 상위) 상세 캐시를 백그라운드 스레드에서 미리 채운다.
    랜딩/개요 페이지를 보는 동안 미리 데워둬서, 실제로 상세 페이지로 들어갔을 때는 캐시
    적중으로 거의 즉시 응답되게 한다 — 이미 따뜻한 항목은 건너뛰어 불필요한 호출을 피한다."""
    tickers = (
        [item['ticker'] for item in FEATURED_ETF_LIST]
        + [item['ticker'] for item in US_TOP_MARKET_CAP_LIST]
        + [item['ticker'] for item in _load_korean_stock_master()[:3]]
    )
    for raw_ticker in tickers:
        symbol = _normalize_yahoo_symbol(raw_ticker)
        detail_cache_key = _cache_key('etf', 'detail-response', symbol)
        if cache.get(detail_cache_key) is not None:
            continue
        try:
            shared_data = _build_etf_shared_data(symbol)
            if shared_data is not None:
                cache.set(detail_cache_key, shared_data, DETAIL_RESPONSE_CACHE_TTL)
        except Exception as exc:
            print(f'Popular Ticker Warm Error for {symbol}: {exc}')


def _trigger_popular_ticker_warm():
    lock_key = _cache_key('etf', 'popular-warm-lock')
    if cache.get(lock_key) is not None:
        return
    cache.set(lock_key, True, 60)  # 동시 요청들이 워밍 스레드를 중복 실행하지 않도록 짧게 락
    threading.Thread(target=_warm_popular_ticker_cache, daemon=True).start()


@api_view(['GET'])
def api_etf_detail(request, ticker_symbol):
    """Stock/ETF detail API — Yahoo Finance(시세/차트) + 토스증권(국내 종목정보) + Naver(뉴스).

    종목 공통 데이터(_build_etf_shared_data)는 캐시하고, 보유 여부(개인정보)는 캐시된 dict를
    그대로 변형하지 않고 매 요청마다 새 dict로 합성한다 — 캐시에 다른 사용자의 보유정보가
    섞여 들어가는 것을 방지한다.
    """
    symbol = _resolve_detail_symbol(ticker_symbol)
    cache_key = _cache_key('etf', 'detail-response', symbol)
    shared_data = cache.get(cache_key)

    if shared_data is None:
        try:
            shared_data = _build_etf_shared_data(symbol)
        except Exception as exc:
            print(f'Yahoo Detail Error for {symbol}: {exc}')
            return Response({
                'etf': {'name': symbol, 'ticker': symbol, 'category': '데이터 분석 중'},
                'current_price': 0,
                'error': '서버 혼잡',
            })
        if shared_data is None:
            return Response({'error': 'ETF not found'}, status=404)
        cache.set(cache_key, shared_data, DETAIL_RESPONSE_CACHE_TTL)

    holding = _get_holding(request.user, shared_data['etf']['name'])
    return Response({**shared_data, 'holding': holding})
