from pathlib import Path

from product import Product
from inventory import Inventory
from sales import SalesManager
from storage import Storage
from analytics import SalesAnalytics


def show_products(products):
    """Display products and their current stock."""
    if not products:
        print("No products found.")
        return

    for product in products:
        print(
            f"{product.product_id} | {product.name} | "
            f"Rp {product.selling_price:,} | Stock: {product.stock}"
        )


def read_integer(prompt):
    """Read a whole number from the user."""
    try:
        return int(input(prompt))
    except ValueError:
        raise ValueError("Please enter a whole number.") from None


def create_sample_inventory():
    """Create sample products when no saved data exists."""
    inventory = Inventory()

    inventory.add_product(
        Product(
            "P001", "Mineral Water", "Beverages",
            3000, 5000, 10
        )
    )

    inventory.add_product(
        Product(
            "P002", "Coffee", "Beverages",
            5000, 8000, 4
        )
    )

    inventory.add_product(
        Product(
            "P003", "Biscuits", "Snacks",
            2000, 4000, 2
        )
    )

    return inventory


def show_sales_summary(analytics):
    """Display sales totals and best-selling products."""
    summary = analytics.sales_summary()

    print("\nSALES SUMMARY")
    print(f"Sales recorded: {summary['sales_count']}")
    print(f"Units sold: {summary['units_sold']}")
    print(f"Revenue: Rp {summary['revenue']:,}")
    print(f"Gross profit: Rp {summary['gross_profit']:,}")

    best_sellers = analytics.best_sellers()

    if not best_sellers.empty:
        print("\nBEST SELLERS BY UNITS SOLD")

        for row in best_sellers.itertuples():
            print(
                f"{row.product_id} | {row.product_name} | "
                f"Units: {row.quantity} | "
                f"Revenue: Rp {row.revenue:,}"
            )


def main():
    project_folder = Path(__file__).resolve().parent

    storage = Storage(
        project_folder / "data" / "store_data.json"
    )

    try:
        saved_data = storage.load_data()

    except (ValueError, OSError) as error:
        print("Cannot load saved data:", error)
        print("The saved file has not been changed.")
        return 1

    if saved_data is None:
        inventory = create_sample_inventory()
        sales_manager = SalesManager(inventory)
        dirty = True

        print("New inventory: sample products loaded.")

    else:
        inventory, sales_manager = saved_data
        dirty = False

        print(
            f"Loaded {len(inventory.view_products())} products and "
            f"{len(sales_manager.view_sales())} sales."
        )

    analytics = SalesAnalytics(sales_manager)

    while True:
        print("\nINVENTORY AND SALES TRACKER")
        print("---------------------------")
        print("1. View products")
        print("2. Add product")
        print("3. Find product")
        print("4. Restock product")
        print("5. View low stock")
        print("6. Record sale")
        print("7. View sales")
        print("8. Save data")
        print("9. Sales summary")
        print("10. Generate sales chart")
        print("0. Save and exit")

        if dirty:
            print("Unsaved changes: choose 8 or 0 to save.")

        try:
            choice = input("Choose an option: ").strip()

            if choice == "1":
                show_products(inventory.view_products())

            elif choice == "2":
                product_id = input("Product ID: ")

                if inventory.find_product(product_id) is not None:
                    raise ValueError("Product ID already exists.")

                name = input("Product name: ")
                category = input("Category: ")
                cost = read_integer("Cost price (IDR): ")
                price = read_integer("Selling price (IDR): ")
                stock = read_integer("Initial stock: ")

                inventory.add_product(
                    Product(
                        product_id,
                        name,
                        category,
                        cost,
                        price,
                        stock
                    )
                )

                dirty = True
                print("Product added successfully.")

            elif choice == "3":
                product_id = input("Product ID: ")
                product = inventory.find_product(product_id)

                if product is None:
                    print("No products found.")
                else:
                    show_products([product])

            elif choice == "4":
                product_id = input("Product ID: ")
                product = inventory.find_product(product_id)

                if product is None:
                    raise ValueError("Product not found.")

                quantity = read_integer("Quantity to add: ")
                product.add_stock(quantity)
                dirty = True

                print(f"Updated stock: {product.stock}")

            elif choice == "5":
                threshold = read_integer("Low-stock threshold: ")

                show_products(
                    inventory.low_stock_products(threshold)
                )

            elif choice == "6":
                product_id = input("Product ID: ")
                quantity = read_integer("Quantity to sell: ")

                sale = sales_manager.record_sale(
                    product_id,
                    quantity
                )

                dirty = True

                print(f"Sale recorded: {sale.sale_id}")
                print(f"Total: Rp {sale.calculate_total():,}")
                print(
                    f"Gross profit: Rp {sale.calculate_profit():,}"
                )

                product = inventory.find_product(product_id)
                print(f"Remaining stock: {product.stock}")

            elif choice == "7":
                sales = sales_manager.view_sales()

                if not sales:
                    print("No sales recorded yet.")

                for sale in sales:
                    print(
                        f"{sale.sale_id} | {sale.date} | "
                        f"{sale.product_name} | "
                        f"Qty: {sale.quantity} | "
                        f"Total: Rp {sale.calculate_total():,} | "
                        f"Gross profit: Rp {sale.calculate_profit():,}"
                    )

            elif choice in ("8", "0"):
                storage.save_data(
                    inventory,
                    sales_manager
                )

                dirty = False
                print("Data saved successfully.")

                if choice == "0":
                    print("Goodbye.")
                    return 0

            elif choice == "9":
                show_sales_summary(analytics)

            elif choice == "10":
                chart_path = analytics.generate_chart(
                    project_folder
                    / "charts"
                    / "sales_by_product.png"
                )

                if chart_path is None:
                    print(
                        "No sales recorded yet. "
                        "Record a sale first."
                    )
                else:
                    print(f"Chart saved: {chart_path}")

            else:
                print("Invalid option. Choose 0 to 10.")

        except ValueError as error:
            print("Error:", error)

        except OSError as error:
            print("File operation failed:", error)
            print(
                "Your session is still open. "
                "Fix the problem and retry."
            )

        except (EOFError, KeyboardInterrupt):
            print("\nSession ended.")

            if dirty:
                print("Unsaved changes were not saved.")

            return 2


if __name__ == "__main__":
    raise SystemExit(main())