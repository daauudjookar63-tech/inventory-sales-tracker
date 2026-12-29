from datetime import datetime


class Transaction:
    """Store the quantity, unit price and date of a transaction."""

    def __init__(self, quantity, unit_price, date=None):
        # Whole-number IDR amounts avoid floating-point rounding errors.
        for value, name in (
            (quantity, "Quantity"),
            (unit_price, "Unit price"),
        ):
            if type(value) is not int or value < 1:
                raise ValueError(
                    f"{name} must be a whole number of at least 1."
                )

        if date is None:
            date = datetime.now().astimezone().isoformat(
                timespec="seconds"
            )

        if not isinstance(date, str):
            raise ValueError("Invalid transaction date.")

        if datetime.fromisoformat(date).utcoffset() is None:
            raise ValueError("Transaction date must include a time zone.")

        self.quantity = quantity
        self.unit_price = unit_price
        self.date = date

    def calculate_total(self):
        """Return the transaction value in whole-number IDR."""
        return self.quantity * self.unit_price
