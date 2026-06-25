"""금/은 현물 가격 조회 API 및 가상화폐·부동산 REIT 지수 조회.

금/은: 제공된 Excel 데이터의 Date, Close/Last 컬럼만 정규화하여 사용한다.
가상화폐·부동산: Yahoo Finance 공개 차트 API 사용 (추가 API 키 불필요).
"""

from datetime import datetime
from functools import lru_cache
from numbers import Real
from pathlib import Path

import pandas as pd
import requests
from django.conf import settings
from django.core.cache import cache
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

# ── Yahoo Finance 공통 설정 ──────────────────────────────────────────────────
_YAHOO_HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'
    )
}
_YAHOO_CACHE_TTL = 300  # 5분

# range → (interval, date_format)
_RANGE_MAP = {
    '1mo':  ('1d',  '%m-%d'),
    '3mo':  ('1d',  '%m-%d'),
    '6mo':  ('1wk', '%Y-%m-%d'),
    '1y':   ('1wk', '%Y-%m-%d'),
    '2y':   ('1mo', '%Y-%m'),
    '5y':   ('1mo', '%Y-%m'),
    '10y':  ('3mo', '%Y-%m'),
}

CRYPTO_ASSETS = {
    'bitcoin':  {'ticker': 'BTC-USD', 'label': 'Bitcoin',  'unit': 'USD', 'color': '#F7931A'},
    'ethereum': {'ticker': 'ETH-USD', 'label': 'Ethereum', 'unit': 'USD', 'color': '#627EEA'},
}

REALESTATE_ASSETS = {
    'kr-reit': {'ticker': '329200.KS', 'label': '한국 부동산 REITs (TIGER)', 'unit': 'KRW'},
    'us-reit': {'ticker': 'VNQ',       'label': '미국 부동산 REITs (VNQ)',   'unit': 'USD'},
}


def _fetch_yahoo(ticker: str, range_val: str) -> dict | None:
    """Yahoo Finance 공개 chart API에서 종가 시계열과 주요 메타를 가져온다."""
    cache_key = f'commodity:yahoo:{ticker}:{range_val}'
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    interval, date_fmt = _RANGE_MAP.get(range_val, ('1d', '%m-%d'))
    try:
        resp = requests.get(
            f'https://query2.finance.yahoo.com/v8/finance/chart/{ticker}',
            params={'range': range_val, 'interval': interval},
            headers=_YAHOO_HEADERS,
            timeout=8,
        )
        resp.raise_for_status()
        result = resp.json()['chart']['result'][0]
        meta = result.get('meta', {})
        timestamps = result.get('timestamp') or []
        closes = (result.get('indicators', {}).get('quote') or [{}])[0].get('close') or []

        prices = []
        for ts, close in zip(timestamps, closes):
            if close is None:
                continue
            prices.append({'date': datetime.fromtimestamp(ts).strftime(date_fmt), 'price': float(close)})

        data = {
            'prices': prices,
            'currency': meta.get('currency', ''),
            'current_price': meta.get('regularMarketPrice') or (prices[-1]['price'] if prices else None),
            'prev_close': meta.get('chartPreviousClose'),
            'day_high': meta.get('regularMarketDayHigh'),
            'day_low': meta.get('regularMarketDayLow'),
            'week52_high': meta.get('fiftyTwoWeekHigh'),
            'week52_low': meta.get('fiftyTwoWeekLow'),
            'name': meta.get('longName') or meta.get('shortName', ticker),
        }
        cache.set(cache_key, data, _YAHOO_CACHE_TTL)
        return data
    except Exception as exc:
        print(f'Yahoo History Error for {ticker}: {exc}')
        return None


ASSET_FILES = {
    "gold": "Gold_prices.xlsx",
    "silver": "Silver_prices.xlsx",
}
PRICE_DATA_DIR = Path(settings.BASE_DIR).parent / "DB" / "data"


@lru_cache(maxsize=len(ASSET_FILES))
def _load_price_data(asset_type: str) -> pd.DataFrame:
    """Excel 원본을 읽고 API에서 사용할 date/price 데이터로 정규화한다.

    lru_cache를 사용해 요청마다 같은 Excel 파일을 다시 읽지 않는다.
    서버를 재시작하면 캐시가 초기화되어 변경된 원본을 다시 읽는다.
    """
    data_path = PRICE_DATA_DIR / ASSET_FILES[asset_type]

    if not data_path.exists():
        raise FileNotFoundError(f"가격 데이터 파일을 찾을 수 없습니다: {data_path}")

    raw_data = pd.read_excel(
        data_path,
        usecols=["Date", "Close/Last"],
        engine="openpyxl",
    )

    # openpyxl이 반환하는 datetime, 문자열 날짜, Excel 일련번호를 모두 처리한다.
    # 숫자 일련번호를 일반 datetime으로 파싱하면 1970년 기준 나노초로
    # 오인될 수 있으므로 셀의 원래 타입에 따라 변환 방식을 나눈다.
    def parse_excel_date(value):
        if isinstance(value, Real) and not isinstance(value, bool):
            return pd.to_datetime(
                value,
                unit="D",
                origin="1899-12-30",
                errors="coerce",
            )
        return pd.to_datetime(value, errors="coerce")

    raw_data["date"] = raw_data["Date"].map(parse_excel_date)

    # "1,967.10"처럼 천 단위 구분자가 있는 값을 숫자로 변환한다.
    raw_data["price"] = pd.to_numeric(
        raw_data["Close/Last"].astype("string").str.replace(",", "", regex=False),
        errors="coerce",
    )

    # 날짜/가격 결측치와 중복 날짜를 제거하고 오름차순으로 정렬한다.
    normalized = (
        raw_data[["date", "price"]]
        .dropna(subset=["date", "price"])
        .drop_duplicates(subset=["date"], keep="last")
        .sort_values("date")
        .reset_index(drop=True)
    )
    normalized["date"] = normalized["date"].dt.date
    return normalized


def _parse_date(value: str | None, parameter_name: str):
    """YYYY-MM-DD 파라미터를 date로 변환하고 오류 메시지를 통일한다."""
    if not value:
        return None, None

    parsed = pd.to_datetime(value, format="%Y-%m-%d", errors="coerce")
    if pd.isna(parsed):
        return None, f"{parameter_name}는 YYYY-MM-DD 형식이어야 합니다."
    return parsed.date(), None


@api_view(["GET"])
@permission_classes([AllowAny])
def commodity_prices(request):
    """자산 종류와 선택 기간에 해당하는 현물 가격을 JSON으로 반환한다."""
    # 명세의 asset_type을 기본으로 사용하고 기존 계획의 asset도 호환한다.
    asset_type = (
        request.query_params.get("asset_type")
        or request.query_params.get("asset")
        or "gold"
    ).lower()

    if asset_type not in ASSET_FILES:
        return Response(
            {"detail": "asset_type은 gold 또는 silver여야 합니다."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    start_date, start_error = _parse_date(
        request.query_params.get("start_date") or request.query_params.get("start"),
        "start_date",
    )
    end_date, end_error = _parse_date(
        request.query_params.get("end_date") or request.query_params.get("end"),
        "end_date",
    )
    if start_error or end_error:
        return Response(
            {"detail": start_error or end_error},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if start_date and end_date and start_date > end_date:
        return Response(
            {"detail": "start_date는 end_date보다 늦을 수 없습니다."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        data = _load_price_data(asset_type).copy()
    except (FileNotFoundError, ValueError, ImportError, OSError) as exc:
        return Response(
            {"detail": f"가격 데이터를 불러오지 못했습니다: {exc}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    if start_date:
        data = data[data["date"] >= start_date]
    if end_date:
        data = data[data["date"] <= end_date]

    prices = [
        {"date": row.date.isoformat(), "price": float(row.price)}
        for row in data.itertuples(index=False)
    ]
    return Response(
        {
            "asset_type": asset_type,
            "count": len(prices),
            "start_date": start_date.isoformat() if start_date else None,
            "end_date": end_date.isoformat() if end_date else None,
            "prices": prices,
        }
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def crypto_prices(request):
    """비트코인·이더리움 시세 (Yahoo Finance 공개 API 사용)."""
    asset = request.query_params.get("asset", "bitcoin").lower()
    range_val = request.query_params.get("range", "1mo")

    if asset not in CRYPTO_ASSETS:
        return Response({"detail": "asset은 bitcoin 또는 ethereum이어야 합니다."}, status=status.HTTP_400_BAD_REQUEST)
    if range_val not in _RANGE_MAP:
        return Response({"detail": f"range는 {list(_RANGE_MAP)} 중 하나여야 합니다."}, status=status.HTTP_400_BAD_REQUEST)

    info = CRYPTO_ASSETS[asset]
    data = _fetch_yahoo(info["ticker"], range_val)
    if data is None:
        return Response({"detail": "가격 데이터를 불러오지 못했습니다."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response({
        "asset": asset,
        "label": info["label"],
        "unit": info["unit"],
        "color": info["color"],
        "count": len(data["prices"]),
        "prices": data["prices"],
        "current_price": data["current_price"],
        "prev_close": data["prev_close"],
        "day_high": data["day_high"],
        "day_low": data["day_low"],
        "week52_high": data["week52_high"],
        "week52_low": data["week52_low"],
        "name": data["name"],
    })


@api_view(["GET"])
@permission_classes([AllowAny])
def realestate_prices(request):
    """부동산 REIT ETF 지수 (Yahoo Finance 공개 API 사용, 추가 API 키 불필요)."""
    asset = request.query_params.get("asset", "kr-reit").lower()
    range_val = request.query_params.get("range", "1y")

    if asset not in REALESTATE_ASSETS:
        return Response({"detail": "asset은 kr-reit 또는 us-reit이어야 합니다."}, status=status.HTTP_400_BAD_REQUEST)
    if range_val not in _RANGE_MAP:
        return Response({"detail": f"range는 {list(_RANGE_MAP)} 중 하나여야 합니다."}, status=status.HTTP_400_BAD_REQUEST)

    info = REALESTATE_ASSETS[asset]
    data = _fetch_yahoo(info["ticker"], range_val)
    if data is None:
        return Response({"detail": "가격 데이터를 불러오지 못했습니다."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response({
        "asset": asset,
        "label": info["label"],
        "unit": info["unit"],
        "count": len(data["prices"]),
        "prices": data["prices"],
        "current_price": data["current_price"],
        "prev_close": data["prev_close"],
        "day_high": data["day_high"],
        "day_low": data["day_low"],
        "week52_high": data["week52_high"],
        "week52_low": data["week52_low"],
        "name": data["name"],
    })
