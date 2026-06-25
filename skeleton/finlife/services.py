"""금융상품통합비교공시 API의 예금·적금 신규 데이터 적재 서비스."""

import requests
from django.conf import settings
from django.db import transaction

from .models import DepositOptions, DepositProducts, SavingOptions, SavingProducts


FINLIFE_BASE_URL = "http://finlife.fss.or.kr/finlifeapi"
DEPOSIT_ENDPOINT = f"{FINLIFE_BASE_URL}/depositProductsSearch.json"
SAVING_ENDPOINT = f"{FINLIFE_BASE_URL}/savingProductsSearch.json"
DEFAULT_TOP_FIN_GRP_NO = "020000"
REQUEST_TIMEOUT = 30


class FinlifeAPIError(Exception):
    """금융감독원 API 설정 또는 응답 오류."""


def _to_float(value, sentinel=-1.0):
    if value in (None, "", "-"):
        return sentinel
    try:
        return float(value)
    except (TypeError, ValueError):
        return sentinel


def _to_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _fetch(endpoint, page_no=1, top_fin_grp_no=DEFAULT_TOP_FIN_GRP_NO):
    api_key = settings.FINLIFE_API_KEY
    if not api_key:
        raise FinlifeAPIError("FINLIFE_API_KEY가 설정되지 않았습니다. (.env 확인)")

    response = requests.get(
        endpoint,
        params={
            "auth": api_key,
            "topFinGrpNo": top_fin_grp_no,
            "pageNo": page_no,
        },
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()

    try:
        payload = response.json()
    except requests.exceptions.JSONDecodeError as exc:
        raise FinlifeAPIError("금융감독원 API가 올바른 JSON을 반환하지 않았습니다.") from exc

    result = payload.get("result")
    if not isinstance(result, dict):
        raise FinlifeAPIError("금융감독원 API 응답에 result 데이터가 없습니다.")

    err_cd = result.get("err_cd")
    if err_cd and err_cd != "000":
        raise FinlifeAPIError(
            f"API 오류: {result.get('err_msg', 'Unknown')} (err_cd={err_cd})"
        )
    return result


def _iter_pages(endpoint, top_fin_grp_no=DEFAULT_TOP_FIN_GRP_NO):
    page_no = 1
    while True:
        result = _fetch(endpoint, page_no=page_no, top_fin_grp_no=top_fin_grp_no)
        yield result
        max_page = _to_int(result.get("max_page_no"), default=page_no)
        if page_no >= max_page:
            break
        page_no += 1


def _new_stats():
    return {
        "products_created": 0,
        "products_skipped": 0,
        "options_created": 0,
        "options_skipped": 0,
        "options_orphaned": 0,
    }


def _with_legacy_counts(stats):
    """기존 화면·관리 기능과의 호환을 위해 신규 저장 건수를 함께 제공한다."""
    return {
        **stats,
        "products": stats["products_created"],
        "options": stats["options_created"],
    }


@transaction.atomic
def update_deposit_products(top_fin_grp_no=DEFAULT_TOP_FIN_GRP_NO):
    """신규 예금 상품과 신규 기간·금리 옵션만 저장한다."""
    stats = _new_stats()

    for result in _iter_pages(DEPOSIT_ENDPOINT, top_fin_grp_no):
        for base in result.get("baseList", []):
            product_code = base.get("fin_prdt_cd")
            if not product_code:
                continue

            _, created = DepositProducts.objects.get_or_create(
                fin_prdt_cd=product_code,
                defaults={
                    "kor_co_nm": base.get("kor_co_nm", ""),
                    "fin_prdt_nm": base.get("fin_prdt_nm", ""),
                    "etc_note": base.get("etc_note", ""),
                    "join_deny": _to_int(base.get("join_deny")),
                    "join_member": base.get("join_member", ""),
                    "join_way": base.get("join_way", ""),
                    "spcl_cnd": base.get("spcl_cnd", ""),
                },
            )
            stats["products_created" if created else "products_skipped"] += 1

        for option in result.get("optionList", []):
            product_code = option.get("fin_prdt_cd")
            product = DepositProducts.objects.filter(fin_prdt_cd=product_code).first()
            if product is None:
                stats["options_orphaned"] += 1
                continue

            _, created = DepositOptions.objects.get_or_create(
                product=product,
                intr_rate_type_nm=option.get("intr_rate_type_nm", ""),
                save_trm=_to_int(option.get("save_trm")),
                defaults={
                    "fin_prdt_cd": product_code,
                    "intr_rate": _to_float(option.get("intr_rate")),
                    "intr_rate2": _to_float(option.get("intr_rate2")),
                },
            )
            stats["options_created" if created else "options_skipped"] += 1

    return _with_legacy_counts(stats)


@transaction.atomic
def update_saving_products(top_fin_grp_no=DEFAULT_TOP_FIN_GRP_NO):
    """신규 적금 상품과 신규 기간·금리·적립유형 옵션만 저장한다."""
    stats = _new_stats()

    for result in _iter_pages(SAVING_ENDPOINT, top_fin_grp_no):
        for base in result.get("baseList", []):
            product_code = base.get("fin_prdt_cd")
            if not product_code:
                continue

            _, created = SavingProducts.objects.get_or_create(
                fin_prdt_cd=product_code,
                defaults={
                    "kor_co_nm": base.get("kor_co_nm", ""),
                    "fin_prdt_nm": base.get("fin_prdt_nm", ""),
                    "etc_note": base.get("etc_note", ""),
                    "join_deny": _to_int(base.get("join_deny")),
                    "join_member": base.get("join_member", ""),
                    "join_way": base.get("join_way", ""),
                    "spcl_cnd": base.get("spcl_cnd", ""),
                },
            )
            stats["products_created" if created else "products_skipped"] += 1

        for option in result.get("optionList", []):
            product_code = option.get("fin_prdt_cd")
            product = SavingProducts.objects.filter(fin_prdt_cd=product_code).first()
            if product is None:
                stats["options_orphaned"] += 1
                continue

            _, created = SavingOptions.objects.get_or_create(
                product=product,
                intr_rate_type_nm=option.get("intr_rate_type_nm", ""),
                rsrv_type_nm=option.get("rsrv_type_nm", "정액적립식"),
                save_trm=_to_int(option.get("save_trm")),
                defaults={
                    "fin_prdt_cd": product_code,
                    "intr_rate": _to_float(option.get("intr_rate")),
                    "intr_rate2": _to_float(option.get("intr_rate2")),
                },
            )
            stats["options_created" if created else "options_skipped"] += 1

    return _with_legacy_counts(stats)


def update_all_products(top_fin_grp_no=DEFAULT_TOP_FIN_GRP_NO):
    """SQLite 동시 쓰기 충돌을 피하도록 예금과 적금을 순서대로 적재한다."""
    return {
        "deposit": update_deposit_products(top_fin_grp_no),
        "saving": update_saving_products(top_fin_grp_no),
    }
