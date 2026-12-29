import json
import os
from pathlib import Path
import tempfile

from product import Product
from inventory import Inventory
from sales import Sale, SalesManager


class Storage:
    """Save inventory and sales together in one JSON file."""

    def __init__(self, file_path):
        self.file_path = Path(file_path)

    def save_data(self, inventory, sales_manager):
        products = []

        for product in inventory.view_products():
            products.append({
                "product_id": product.product_id,
                "name": product.name,
                "category": product.category,
                "cost_price": product.cost_price,
                "selling_price": product.selling_price,
                "stock": product.stock,
            })

        data = {
            "format_version": 1,
            "products": products,
            "sales": [
                sale.to_dict()
                for sale in sales_manager.view_sales()
            ],
        }

        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.file_path.parent,
                suffix=".tmp",
                delete=False
            ) as file:
                temporary_path = Path(file.name)

                json.dump(
                    data,
                    file,
                    indent=2,
                    ensure_ascii=False
                )

                file.flush()
                os.fsync(file.fileno())

            # Replace the saved file only after the new file is complete.
            os.replace(temporary_path, self.file_path)

        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def load_data(self):
        try:
            text = self.file_path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return None

        try:
            data = json.loads(text)

            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object.")

            version = data.get("format_version")

            if type(version) is not int or version != 1:
                raise ValueError("Unsupported saved-data version.")

            if not isinstance(data.get("products"), list):
                raise ValueError("Invalid products list.")

            if not isinstance(data.get("sales"), list):
                raise ValueError("Invalid sales list.")

            inventory = Inventory()

            for record in data["products"]:
                inventory.add_product(Product(**record))

            # Restoring history must not subtract stock a second time.
            sales = [
                Sale(**record)
                for record in data["sales"]
            ]

            sales_manager = SalesManager(inventory, sales)

            return inventory, sales_manager

        except (ValueError, TypeError) as error:
            raise ValueError(
                f"Invalid saved data: {error}"
            ) from error