import json
from datetime import datetime
from pathlib import Path
import tempfile
import unittest

from inventory import Inventory
from product import Product
from sales import Sale, SalesManager
from storage import Storage
from transaction import Transaction


class InheritanceTests(unittest.TestCase):
    """Check inherited behavior and compatibility with saved sales."""

    def setUp(self):
        self.record = {
            "sale_id": "S0001",
            "product_id": "P001",
            "product_name": "Mineral Water",
            "quantity": 3,
            "unit_price": 5000,
            "unit_cost": 3000,
            "date": "2026-12-27T00:37:28+07:00",
        }

    def test_sale_inherits_total_and_adds_profit(self):
        sale = Sale(**self.record)
        self.assertIsInstance(sale, Transaction)
        self.assertEqual(sale.calculate_total(), 15000)
        self.assertEqual(sale.calculate_profit(), 6000)

    def test_invalid_inherited_fields_rejected(self):
        cases = {
            "quantity": [0, -1, True, 1.5, "2"],
            "unit_price": [0, -1, True, 1.5, "5000"],
            "date": ["", "invalid", "2026-12-27T12:00:00", 123],
        }

        for field, values in cases.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    record = dict(self.record)
                    record[field] = value
                    with self.assertRaises(ValueError):
                        Sale(**record)

    def test_invalid_sale_fields_rejected(self):
        cases = {
            "sale_id": ["", "S1", "X0001", None],
            "product_id": ["", " ", None],
            "product_name": ["", " ", None],
            "unit_cost": [-1, True, 1.5, "3000"],
        }

        for field, values in cases.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    record = dict(self.record)
                    record[field] = value
                    with self.assertRaises(ValueError):
                        Sale(**record)

    def test_dates_preserved_or_generated_with_timezone(self):
        restored = Sale(**self.record)
        self.assertEqual(restored.date, self.record["date"])

        record = dict(self.record)
        record.pop("date")
        new_sale = Sale(**record)
        self.assertIsNotNone(
            datetime.fromisoformat(new_sale.date).utcoffset()
        )

    def test_existing_saved_format_round_trip(self):
        # This fixture uses the JSON format from before inheritance.
        data = {
            "format_version": 1,
            "products": [{
                "product_id": "P001",
                "name": "Mineral Water",
                "category": "Beverages",
                "cost_price": 3000,
                "selling_price": 5000,
                "stock": 7,
            }],
            "sales": [self.record],
        }

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "store_data.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            storage = Storage(path)
            inventory, manager = storage.load_data()

            sale = manager.view_sales()[0]
            self.assertIsInstance(sale, Transaction)
            self.assertEqual(sale.to_dict(), self.record)
            self.assertEqual(sale.calculate_total(), 15000)
            self.assertEqual(inventory.find_product("P001").stock, 7)

            storage.save_data(inventory, manager)
            self.assertEqual(
                json.loads(path.read_text(encoding="utf-8")), data
            )

    def test_failed_sale_does_not_use_an_id(self):
        inventory = Inventory()
        inventory.add_product(
            Product("P001", "Mineral Water", "Beverages", 3000, 5000, 10)
        )
        manager = SalesManager(inventory)

        with self.assertRaises(ValueError):
            manager.record_sale("P001", 11)

        self.assertEqual(manager.view_sales(), [])
        self.assertEqual(inventory.find_product("P001").stock, 10)

        sale = manager.record_sale("P001", 1)
        self.assertIsInstance(sale, Transaction)
        self.assertEqual(sale.sale_id, "S0001")
        self.assertEqual(inventory.find_product("P001").stock, 9)


if __name__ == "__main__":
    unittest.main(verbosity=2)