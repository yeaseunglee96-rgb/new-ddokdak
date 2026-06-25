"""
네이버페이 '내 자산' 캡쳐 이미지를 Gemini Vision에 보내 OCR + 카테고리 분류를 한 번에 처리한다.
"""
import json
import re
import time

from django.conf import settings
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

from assets.models import Asset

# Gemini가 일시적으로 과부하(503 UNAVAILABLE)일 때 자동으로 몇 번 더 시도해본다.
MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 2

SYSTEM_PROMPT = """당신은 한국 핀테크 앱(네이버페이, 토스 등) 자산 화면 캡쳐를 분석하는 OCR 분석기입니다.
이미지에 보이는 모든 자산 항목을 추출하여 아래 3개 카테고리와 세부 유형(asset_type)으로 분류하세요.

[카테고리(category)]
- HOLD_INVEST: 보유·투자 (은행 예적금, 증권/주식/ETF, 가상자산 등)
- INSURANCE_PENSION: 보험·연금 (보험사 상품, 연금저축, IRP 등)
- REAL_ESTATE_ETC: 부동산 및 기타 (부동산, 자동차, 기타 자산)

[세부 유형(asset_type) — 아래 코드 중 하나를 반드시 선택]
- DEPOSIT: 예금, 보통예금, 저축예금 등 입출금이 자유로운 통장 (예: "OOONE통장-저축예금", "주거래 우대통장")
- SAVINGS: 적금 (정기적으로 납입하는 상품, 이름에 "적금" 포함)
- FOREIGN_CURRENCY: 외화예금/외화통장 (이름에 "외화", "트래블", "달러" 등 포함)
- STOCK: 개별 주식 종목 (증권 탭의 회사명/종목명)
- ETF: ETF 상품
- FUND: 펀드
- CRYPTO: 가상자산/코인
- INSURANCE: 보험사 상품 (보장성/저축성 보험)
- PENSION: 연금저축, IRP, 퇴직연금 등
- REAL_ESTATE: 부동산
- VEHICLE: 자동차
- OTHER: 위에 해당하지 않는 기타 자산

[추출 규칙]
1. 화면에 보이는 소제목(예: "은행", "증권", "보험사", "연금")을 group 필드에 그대로 적으세요.
2. institution은 항목명 앞에 붙는 기관/브랜드명입니다 (예: "신한", "KB국민"). 증권 종목의 경우 증권사명이 따로 표시되어 있으면 institution에 적고, 없으면 빈 문자열로 두세요.
3. item_name은 화면에 표시된 항목 전체 이름입니다 (예: "신한 주거래 우대통장(저축예금)"). 증권은 종목명(예: "LG전자", "삼성전자")을 그대로 item_name으로 쓰고, 종목마다 각각 별도의 항목으로 추출하세요.
4. 증권/주식/ETF 항목에 평가금액이 원화 숫자로 표시되어 있다면 반드시 amount로 추출하세요. 등락률(%)이나 수익률, ▲/▼ 같은 부호는 amount에 포함하지 말고 무시하세요. "평가금액보기"처럼 숫자 없이 링크/버튼 텍스트만 있어 실제 금액이 화면에 보이지 않는 경우에만 그 항목은 추출하지 마세요.
5. amount는 숫자만 추출하세요. "원", ",", "▲", "▼" 등 기호는 모두 제거하고 정수로만 표현하세요.
6. asset_type이 STOCK/ETF/FUND/CRYPTO인 항목은 화면에 "보유수량"(예: "10주", "0.5개") 또는 "현재가"/"1주당"(예: "71,000원") 정보가 같이 보이면 quantity, current_price로도 추출하세요. 둘 다 숫자만 남기고 단위(주, 원, 개 등)는 제거하세요. 화면에 보이지 않으면 null로 두세요.
7. "소비", "대출" 탭의 항목은 절대 추출하지 마세요. 오직 보유·투자 / 보험·연금 / 부동산 및 기타에 해당하는 항목만 추출하세요.
8. 합계/총액 행("총 X원" 등)은 항목으로 추출하지 마세요. 개별 항목만 추출하세요.
9. 반드시 아래 JSON 형식으로만 응답하세요. 다른 설명 텍스트를 절대 포함하지 마세요. quantity/current_price가 없으면 null로 넣으세요.

[JSON 형식]
{
  "items": [
    {"category": "HOLD_INVEST", "asset_type": "DEPOSIT", "group": "은행", "institution": "신한", "item_name": "신한 주거래 우대통장(저축예금)", "amount": 410602, "quantity": null, "current_price": null},
    {"category": "HOLD_INVEST", "asset_type": "STOCK", "group": "증권", "institution": "", "item_name": "LG전자", "amount": 710000, "quantity": 10, "current_price": 71000}
  ]
}
"""

VALID_CATEGORIES = {c.value for c in Asset.Category}
VALID_ASSET_TYPES = {t.value for t in Asset.AssetType}


class GeminiOCRError(Exception):
    pass


def _build_client():
    api_key = (getattr(settings, 'GEMINI_API_KEY', '') or '').strip()
    if not api_key:
        raise GeminiOCRError('GEMINI_API_KEY가 설정되어 있지 않습니다. .env를 확인하세요.')

    model_name = getattr(settings, 'GEMINI_MODEL', 'gemini-2.5-flash') or 'gemini-2.5-flash'
    return genai.Client(api_key=api_key), model_name


def _coerce_amount(raw_amount) -> int:
    if isinstance(raw_amount, (int, float)):
        return int(raw_amount)
    digits = re.sub(r'[^0-9]', '', str(raw_amount or ''))
    return int(digits) if digits else 0


def _coerce_decimal(raw_value, decimal_places=8):
    if raw_value is None:
        return None
    if isinstance(raw_value, (int, float)):
        value = float(raw_value)
    else:
        cleaned = re.sub(r'[^0-9.]', '', str(raw_value))
        if not cleaned:
            return None
        value = float(cleaned)
    # DB 컬럼 정밀도(quantity decimal_places=8, current_price decimal_places=2)를 넘기면
    # DRF가 "소수점 자릿수가 N를 초과" 에러를 내므로 모델 응답 단계에서 미리 반올림해 방어한다.
    return round(value, decimal_places)


def extract_assets_from_image(image_bytes: bytes, mime_type: str) -> list[dict]:
    """이미지를 Gemini에 보내 {category, group, institution, item_name, amount} 항목 리스트를 반환한다."""
    client, model_name = _build_client()

    response = None
    last_exc = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=[
                    SYSTEM_PROMPT,
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                ],
                config=types.GenerateContentConfig(response_mime_type='application/json'),
            )
            break
        except genai_errors.ServerError as exc:
            # 503 UNAVAILABLE 등 일시적인 서버 과부하는 잠깐 쉬었다가 재시도하면 풀리는 경우가 많다.
            last_exc = exc
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_BACKOFF_SECONDS * attempt)
                continue
            raise GeminiOCRError(
                'Gemini 서버가 일시적으로 혼잡합니다(503). 잠시 후 다시 시도해주세요.'
            ) from exc
        except Exception as exc:
            raise GeminiOCRError(f'Gemini 호출에 실패했습니다: {exc}') from exc

    if response is None:
        raise GeminiOCRError(
            'Gemini 서버가 일시적으로 혼잡합니다(503). 잠시 후 다시 시도해주세요.'
        ) from last_exc

    raw_text = (response.text or '').strip()
    try:
        parsed = json.loads(raw_text)
    except (TypeError, ValueError) as exc:
        raise GeminiOCRError(f'Gemini 응답을 JSON으로 해석할 수 없습니다: {exc}') from exc

    items = parsed.get('items', []) if isinstance(parsed, dict) else []
    cleaned = []
    for item in items:
        category = item.get('category')
        if category not in VALID_CATEGORIES:
            continue
        item_name = (item.get('item_name') or '').strip()
        if not item_name:
            continue
        asset_type = item.get('asset_type')
        if asset_type not in VALID_ASSET_TYPES:
            asset_type = Asset.AssetType.OTHER

        amount = _coerce_amount(item.get('amount'))
        quantity = _coerce_decimal(item.get('quantity'), decimal_places=8)
        current_price = _coerce_decimal(item.get('current_price'), decimal_places=2)
        # 평가금액이 화면에 안 보이지만 수량*현재가는 보이는 경우를 위한 보완 계산
        if not amount and quantity and current_price:
            amount = round(quantity * current_price)

        cleaned.append({
            'category': category,
            'asset_type': asset_type,
            'group': (item.get('group') or '').strip(),
            'institution': (item.get('institution') or '').strip(),
            'item_name': item_name,
            'amount': amount,
            'quantity': quantity,
            'current_price': current_price,
        })
    return cleaned
