import re

from transaction import Transaction


class Sale(Transaction):
    """Extend a transaction with product details and gross profit."""

    def __init__(self, sale_id, product_id, product_name, quantity,
                 unit_price, unit_cost, date=None):
        if not all(isinstance(value, str) and value.strip()
                   for value in (sale_id, product_id, product_name)):
            raise ValueError("Sale details cannot be empty.")

        if not re.fullmatch(r"S[0-9]{4,}", sale_id):
            raise ValueError("Invalid sale ID.")

        if type(unit_cost) is not int or unit_cost < 0:
            raise ValueError(
                "Unit cost must be a whole number of at least 0."
            )

        # Reuse the parent's validation, date handling and total method.
        super().__init__(quantity, unit_price, date)

        # Snapshot the product details and cost at the time of the sale.
        self.sale_id = sale_id
        self.product_id = product_id.strip().upper()
        self.product_name = product_name.strip()
        self.unit_cost = unit_cost

    def calculate_profit(self):
        """Return gross profit before other business expenses."""
        return self.quantity * (self.unit_price - self.unit_cost)

    def to_dict(self):
        """Preserve the existing JSON format for saved sales."""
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
        """Record a sale only after the stock update succeeds."""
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
        """Return a copy of the sales list."""
        return list(self._sales)