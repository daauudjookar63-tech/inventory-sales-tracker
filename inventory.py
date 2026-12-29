from product import Product


class Inventory:
    """Manage the products available in the shop."""

    def __init__(self):
        self._products = {}

    def add_product(self, product):
        """Add a product without replacing an existing ID."""
        if not isinstance(product, Product):
            raise ValueError("Only Product objects can be added.")

        if product.product_id in self._products:
            raise ValueError("Product ID already exists.")

        self._products[product.product_id] = product

    def find_product(self, product_id):
        """Return the matching product, or None if it is missing."""
        if not isinstance(product_id, str) or not product_id.strip():
            raise ValueError("Product ID cannot be empty.")

        product_id = product_id.strip().upper()
        return self._products.get(product_id)

    def view_products(self):
        """Return a list of all products."""
        return list(self._products.values())

    def low_stock_products(self, threshold=5):
        """Return products at or below the stock threshold."""
        if type(threshold) is not int or threshold < 0:
            raise ValueError("Threshold must be a non-negative integer.")

        low_stock = []
        for product in self._products.values():
            if product.stock <= threshold:
                low_stock.append(product)

        return low_stock