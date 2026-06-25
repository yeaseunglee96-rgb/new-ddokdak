from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from finlife.models import DepositOptions, DepositProducts, SavingOptions, SavingProducts
from finlife.services import update_deposit_products, update_saving_products


DEPOSIT_RESULT = {
    "baseList": [
        {
            "fin_prdt_cd": "D001",
            "kor_co_nm": "테스트은행",
            "fin_prdt_nm": "테스트예금",
            "etc_note": "설명",
            "join_deny": "1",
            "join_member": "제한 없음",
            "join_way": "영업점",
            "spcl_cnd": "조건",
        }
    ],
    "optionList": [
        {
            "fin_prdt_cd": "D001",
            "intr_rate_type_nm": "단리",
            "save_trm": "12",
            "intr_rate": "3.1",
            "intr_rate2": "3.5",
        }
    ],
}

SAVING_RESULT = {
    "baseList": [
        {
            "fin_prdt_cd": "S001",
            "kor_co_nm": "테스트은행",
            "fin_prdt_nm": "테스트적금",
            "etc_note": "설명",
            "join_deny": "1",
            "join_member": "제한 없음",
            "join_way": "스마트폰",
            "spcl_cnd": "조건",
        }
    ],
    "optionList": [
        {
            "fin_prdt_cd": "S001",
            "intr_rate_type_nm": "단리",
            "rsrv_type_nm": "정액적립식",
            "save_trm": "12",
            "intr_rate": "3.2",
            "intr_rate2": "3.8",
        }
    ],
}


class FinlifeImportTests(TestCase):
    @patch("finlife.services._iter_pages")
    def test_deposit_import_saves_only_new_records(self, iter_pages):
        iter_pages.return_value = iter([DEPOSIT_RESULT])
        first = update_deposit_products()

        iter_pages.return_value = iter([DEPOSIT_RESULT])
        second = update_deposit_products()

        self.assertEqual(DepositProducts.objects.count(), 1)
        self.assertEqual(DepositOptions.objects.count(), 1)
        self.assertEqual(first["products_created"], 1)
        self.assertEqual(first["options_created"], 1)
        self.assertEqual(second["products_created"], 0)
        self.assertEqual(second["options_created"], 0)
        self.assertEqual(second["products_skipped"], 1)
        self.assertEqual(second["options_skipped"], 1)

    @patch("finlife.services._iter_pages")
    def test_existing_product_is_not_overwritten_but_new_option_is_added(self, iter_pages):
        product = DepositProducts.objects.create(
            fin_prdt_cd="D001",
            kor_co_nm="기존은행",
            fin_prdt_nm="기존상품명",
            etc_note="기존 설명",
            join_deny=1,
            join_member="기존 대상",
            join_way="기존 방식",
            spcl_cnd="기존 조건",
        )
        DepositOptions.objects.create(
            product=product,
            fin_prdt_cd="D001",
            intr_rate_type_nm="단리",
            save_trm=6,
            intr_rate=2.0,
            intr_rate2=2.5,
        )
        result_with_new_option = {
            **DEPOSIT_RESULT,
            "optionList": [
                {
                    **DEPOSIT_RESULT["optionList"][0],
                    "save_trm": "24",
                }
            ],
        }
        iter_pages.return_value = iter([result_with_new_option])

        stats = update_deposit_products()
        product.refresh_from_db()

        self.assertEqual(product.fin_prdt_nm, "기존상품명")
        self.assertEqual(DepositProducts.objects.count(), 1)
        self.assertEqual(DepositOptions.objects.count(), 2)
        self.assertEqual(stats["products_skipped"], 1)
        self.assertEqual(stats["options_created"], 1)

    @patch("finlife.services._iter_pages")
    def test_saving_import_saves_only_new_records(self, iter_pages):
        iter_pages.return_value = iter([SAVING_RESULT])
        first = update_saving_products()

        iter_pages.return_value = iter([SAVING_RESULT])
        second = update_saving_products()

        self.assertEqual(SavingProducts.objects.count(), 1)
        self.assertEqual(SavingOptions.objects.count(), 1)
        self.assertEqual(first["products_created"], 1)
        self.assertEqual(first["options_created"], 1)
        self.assertEqual(second["products_created"], 0)
        self.assertEqual(second["options_created"], 0)

    @patch("finlife.views.update_deposit_products")
    def test_refresh_endpoint_uses_post_and_returns_counts(self, update):
        update.return_value = {
            "products_created": 2,
            "products_skipped": 1,
            "options_created": 4,
            "options_skipped": 3,
            "options_orphaned": 0,
            "products": 2,
            "options": 4,
        }

        get_response = self.client.get(reverse("finlife:save_deposit_products"))
        post_response = self.client.post(reverse("finlife:save_deposit_products"))

        self.assertEqual(get_response.status_code, 405)
        self.assertEqual(post_response.status_code, 200)
        self.assertEqual(post_response.json()["products_created"], 2)
        self.assertEqual(post_response.json()["options_created"], 4)
