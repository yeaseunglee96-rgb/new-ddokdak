from django.test import TestCase
from django.urls import reverse

from .views import ASSET_FILES, PRICE_DATA_DIR, _load_price_data


class CommodityPriceApiTests(TestCase):
    def setUp(self):
        _load_price_data.cache_clear()

    def tearDown(self):
        _load_price_data.cache_clear()

    def test_price_files_exist_in_configured_data_directory(self):
        for filename in ASSET_FILES.values():
            self.assertTrue((PRICE_DATA_DIR / filename).is_file())

    def test_returns_gold_prices_from_excel(self):
        response = self.client.get(
            reverse("commodity:prices"),
            {"asset_type": "gold"},
        )

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["asset_type"], "gold")
        self.assertGreater(body["count"], 0)
        self.assertEqual(body["count"], len(body["prices"]))
        self.assertIn("date", body["prices"][0])
        self.assertIn("price", body["prices"][0])

    def test_date_range_filters_prices(self):
        response = self.client.get(
            reverse("commodity:prices"),
            {
                "asset_type": "silver",
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
            },
        )

        self.assertEqual(response.status_code, 200)
        prices = response.json()["prices"]
        self.assertGreater(len(prices), 0)
        self.assertTrue(all("2024-01-01" <= item["date"] <= "2024-12-31" for item in prices))
