import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import matplotlib
matplotlib.use("Agg")

from product import Product
from inventory import Inventory
from sales import SalesManager
from storage import Storage
from analytics import SalesAnalytics


class SystemTests(unittest.TestCase):
    """Use fresh objects and temporary files for every test."""

    def setUp(self):
        self.inventory = Inventory()

        self.inventory.add_product(
            Product(
                "P001", "Mineral Water", "Beverages",
                3000, 5000, 10
            )
        )

        self.inventory.add_product(
            Product(
                "P002", "Coffee", "Beverages",
                5000, 8000, 4
            )
        )

        self.inventory.add_product(
            Product(
                "P003", "Biscuits", "Snacks",
                2000, 4000, 2
            )
        )

        self.sales = SalesManager(self.inventory)
        self.analytics = SalesAnalytics(self.sales)

        self.temp_folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_folder.cleanup)

        self.data_path = (
            Path(self.temp_folder.name) / "test_data.json"
        )

        self.storage = Storage(self.data_path)

    def record_sample_sales(self):
        self.sales.record_sale("P001", 3)
        self.sales.record_sale("P002", 2)
        self.sales.record_sale("P003", 2)

    def test_01_stock_updates(self):
        product = self.inventory.find_product("P001")
        product.add_stock(5)
        product.remove_stock(3)

        self.assertEqual(product.stock, 12)

    def test_02_invalid_product_details(self):
        valid = [
            "P001", "Water", "Drinks",
            3000, 5000, 10
        ]

        cases = [
            (0, ""),
            (1, " "),
            (2, None),
            (3, -1),
            (3, True),
            (4, 0),
            (4, 1.5),
            (5, -1),
        ]

        for index, value in cases:
            with self.subTest(index=index, value=value):
                details = valid.copy()
                details[index] = value

                with self.assertRaises(ValueError):
                    Product(*details)

    def test_03_invalid_stock_updates(self):
        product = self.inventory.find_product("P001")

        for quantity in (0, -1, True, 1.5, "2"):
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    product.add_stock(quantity)

                with self.assertRaises(ValueError):
                    product.remove_stock(quantity)

                self.assertEqual(product.stock, 10)

        with self.assertRaises(ValueError):
            product.remove_stock(11)

        self.assertEqual(product.stock, 10)

    def test_04_duplicate_product(self):
        original = self.inventory.find_product("P001")

        duplicate = Product(
            "p001", "Other", "Drinks",
            1000, 2000, 99
        )

        with self.assertRaises(ValueError):
            self.inventory.add_product(duplicate)

        self.assertIs(
            self.inventory.find_product("P001"),
            original
        )

        self.assertEqual(
            len(self.inventory.view_products()),
            3
        )

    def test_05_product_search(self):
        product = self.inventory.find_product(" p001 ")

        self.assertEqual(product.name, "Mineral Water")
        self.assertIsNone(
            self.inventory.find_product("P999")
        )

    def test_06_low_stock(self):
        products = self.inventory.low_stock_products(4)

        self.assertEqual(
            [product.product_id for product in products],
            ["P002", "P003"]
        )

        self.assertEqual(
            self.inventory.low_stock_products(0),
            []
        )

        with self.assertRaises(ValueError):
            self.inventory.low_stock_products(-1)

    def test_07_valid_sale(self):
        sale = self.sales.record_sale("P001", 3)

        self.assertEqual(sale.calculate_total(), 15000)
        self.assertEqual(sale.calculate_profit(), 6000)

        self.assertEqual(
            self.inventory.find_product("P001").stock,
            7
        )

        self.assertEqual(len(self.sales.view_sales()), 1)

    def test_08_rejected_sale_changes_nothing(self):
        for quantity in (0, -1, True, 1.5, "2", 11):
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    self.sales.record_sale("P001", quantity)

                self.assertEqual(
                    self.inventory.find_product("P001").stock,
                    10
                )

                self.assertEqual(self.sales.view_sales(), [])

        with self.assertRaises(ValueError):
            self.sales.record_sale("P999", 1)

        self.assertEqual(self.sales.view_sales(), [])

    def test_09_historical_prices(self):
        sale = self.sales.record_sale("P001", 3)

        product = self.inventory.find_product("P001")
        product.selling_price = 9000
        product.cost_price = 4000

        self.assertEqual(sale.calculate_total(), 15000)
        self.assertEqual(sale.calculate_profit(), 6000)

    def test_10_unique_sale_ids(self):
        first = self.sales.record_sale("P001", 1)
        second = self.sales.record_sale("P001", 1)

        self.assertEqual(first.sale_id, "S0001")
        self.assertEqual(second.sale_id, "S0002")

    def test_11_missing_data_file(self):
        self.assertIsNone(self.storage.load_data())
        self.assertFalse(self.data_path.exists())

    def test_12_save_and_reload(self):
        sale = self.sales.record_sale("P001", 3)

        self.storage.save_data(
            self.inventory,
            self.sales
        )

        inventory, sales = self.storage.load_data()

        self.assertEqual(
            inventory.find_product("P001").stock,
            7
        )

        self.assertEqual(
            sales.view_sales()[0].to_dict(),
            sale.to_dict()
        )

    def test_13_sale_id_after_reload(self):
        self.sales.record_sale("P001", 3)

        self.storage.save_data(
            self.inventory,
            self.sales
        )

        inventory, sales = self.storage.load_data()
        sale = sales.record_sale("P001", 1)

        self.assertEqual(sale.sale_id, "S0002")

        self.assertEqual(
            inventory.find_product("P001").stock,
            6
        )

    def test_14_damaged_file_is_preserved(self):
        self.data_path.write_text(
            "broken JSON",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            self.storage.load_data()

        self.assertEqual(
            self.data_path.read_text(encoding="utf-8"),
            "broken JSON"
        )

    def test_15_invalid_saved_records(self):
        self.sales.record_sale("P001", 3)

        self.storage.save_data(
            self.inventory,
            self.sales
        )

        original = self.data_path.read_text(
            encoding="utf-8"
        )

        for case in (
            "duplicate",
            "negative_stock",
            "invalid_version"
        ):
            with self.subTest(case=case):
                data = json.loads(original)

                if case == "duplicate":
                    data["sales"].append(
                        dict(data["sales"][0])
                    )

                elif case == "negative_stock":
                    data["products"][0]["stock"] = -1

                else:
                    data["format_version"] = True

                text = json.dumps(data)

                self.data_path.write_text(
                    text,
                    encoding="utf-8"
                )

                with self.assertRaises(ValueError):
                    self.storage.load_data()

                self.assertEqual(
                    self.data_path.read_text(encoding="utf-8"),
                    text
                )

    def test_16_failed_save_preserves_old_file(self):
        self.storage.save_data(
            self.inventory,
            self.sales
        )

        original = self.data_path.read_bytes()
        self.inventory.find_product("P001").add_stock(5)

        with patch(
            "storage.os.replace",
            side_effect=OSError("Test disk error")
        ):
            with self.assertRaises(OSError):
                self.storage.save_data(
                    self.inventory,
                    self.sales
                )

        self.assertEqual(
            self.data_path.read_bytes(),
            original
        )

        self.assertEqual(
            list(self.data_path.parent.glob("*.tmp")),
            []
        )

    def test_17_empty_analytics(self):
        self.assertEqual(
            self.analytics.sales_summary(),
            {
                "sales_count": 0,
                "units_sold": 0,
                "revenue": 0,
                "gross_profit": 0,
            }
        )

        chart_path = (
            Path(self.temp_folder.name) / "empty.png"
        )

        self.assertIsNone(
            self.analytics.generate_chart(chart_path)
        )

        self.assertFalse(chart_path.exists())

    def test_18_sales_summary_and_ranking(self):
        self.record_sample_sales()

        self.assertEqual(
            self.analytics.sales_summary(),
            {
                "sales_count": 3,
                "units_sold": 7,
                "revenue": 39000,
                "gross_profit": 16000,
            }
        )

        ranking = self.analytics.best_sellers()

        self.assertEqual(
            ranking["product_id"].tolist(),
            ["P001", "P002", "P003"]
        )

    def test_19_repeated_product_sales(self):
        self.sales.record_sale("P001", 1)
        self.sales.record_sale("P001", 2)

        products = self.analytics.product_summary()

        self.assertEqual(len(products), 1)

        self.assertEqual(
            int(products.iloc[0]["quantity"]),
            3
        )

        self.assertEqual(
            int(products.iloc[0]["revenue"]),
            15000
        )

    def test_20_chart_generation(self):
        self.record_sample_sales()

        chart_path = (
            Path(self.temp_folder.name) / "chart.png"
        )

        self.assertEqual(
            self.analytics.generate_chart(chart_path),
            chart_path
        )

        self.assertTrue(chart_path.exists())

        self.assertTrue(
            chart_path.read_bytes().startswith(
                b"\x89PNG\r\n\x1a\n"
            )
        )

        self.assertGreater(
            chart_path.stat().st_size,
            1000
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)