
class Product:
    """Represents a product in the shop inventory."""

    def __init__(self, product_id, name, category,
                 cost_price, selling_price, stock):

        # Validate product information before creating the object.
        if not all(isinstance(value, str) and value.strip()
                   for value in (product_id, name, category)):
            raise ValueError("Product details cannot be empty.")

        if type(cost_price) is not int or cost_price < 0:
            raise ValueError("Cost price must be a non-negative integer.")

        if type(selling_price) is not int or selling_price <= 0:
            raise ValueError("Selling price must be a positive integer.")

        if type(stock) is not int or stock < 0:
            raise ValueError("Stock must be a non-negative integer.")

        self.product_id = product_id.strip().upper()
        self.name = name.strip()
        self.category = category.strip()
        self.cost_price = cost_price
        self.selling_price = selling_price
        self._stock = stock

    @property
    def stock(self):
        """Return the current stock quantity."""
        return self._stock

    def add_stock(self, quantity):
        """Increase stock after validating the quantity."""
        if type(quantity) is not int or quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")

        self._stock += quantity

    def remove_stock(self, quantity):
        """Reduce stock when products are sold."""
        if type(quantity) is not int or quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")

        if quantity > self._stock:
            raise ValueError("Insufficient stock.")

        self._stock -= quantity
