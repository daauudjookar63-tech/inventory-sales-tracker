from datetime import datetime
import re


class Sale:
    """Keep a snapshot of the product and prices used for a sale."""

    def __init__(self, sale_id, product_id, product_name, quantity,
                 unit_price, unit_cost, date=None):
        if not all(isinstance(value, str) and value.strip()
                   for value in (sale_id, product_id, product_name)):
            raise ValueError("Sale details cannot be empty.")

        if not re.fullmatch(r"S[0-9]{4,}", sale_id):
            raise ValueError("Invalid sale ID.")

        for value, minimum, name in (
            (quantity, 1, "Quantity"),
            (unit_price, 1, "Unit price"),
            (unit_cost, 0, "Unit cost"),
        ):
            if type(value) is not int or value < minimum:
                raise ValueError(
                    f"{name} must be a whole number of at least {minimum}."
                )

        if date is None:
            date = datetime.now().astimezone().isoformat(
                timespec="seconds"
            )

        if not isinstance(date, str):
            raise ValueError("Invalid sale date.")

        if datetime.fromisoformat(date).utcoffset() is None:
            raise ValueError("Sale date must include a time zone.")

        self.sale_id = sale_id
        self.product_id = product_id.strip().upper()
        self.product_name = product_name.strip()
        self.quantity = quantity
        self.unit_price = unit_price
        self.unit_cost = unit_cost
        self.date = date

    def calculate_total(self):
        return self.quantity * self.unit_price

    def calculate_profit(self):
        return self.quantity * (self.unit_price - self.unit_cost)

    def to_dict(self):
        return {
            "sale_id": self.sale_id,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "unit_cost": self.unit_cost,
            "date": self.date,
        }


class SalesManager:
    """Manage new sales and validated sales loaded from storage."""

    def __init__(self, inventory, sales=None):
        self._inventory = inventory
        self._sales = list(sales) if sales is not None else []

        if any(not isinstance(sale, Sale) for sale in self._sales):
            raise ValueError("Invalid sales records.")

        ids = [sale.sale_id for sale in self._sales]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate sale IDs in saved data.")

        for sale in self._sales:
            if inventory.find_product(sale.product_id) is None:
                raise ValueError(
                    "A saved sale refers to a missing product."
                )

        self._next_id = max(
            (int(sale.sale_id[1:]) for sale in self._sales),
            default=0
        ) + 1

    def record_sale(self, product_id, quantity):
        product = self._inventory.find_product(product_id)

        if product is None:
            raise ValueError("Product not found.")

        sale = Sale(
            f"S{self._next_id:04d}",
            product.product_id,
            product.name,
            quantity,
            product.selling_price,
            product.cost_price
        )

        product.remove_stock(quantity)
        self._sales.append(sale)
        self._next_id += 1

        return sale

    def view_sales(self):
        return list(self._sales)