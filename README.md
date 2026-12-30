# Inventory and Sales Tracker

A Python command-line application for managing a small shop's inventory, recording sales, and analyzing sales performance.

This application was developed as an Algorithms and Programming final project. It uses simulated product and sales data for demonstration. All prices are stored as whole-number Indonesian Rupiah (IDR).

## Features

- Add, view, and search for products.
- Restock products and identify low-stock items.
- Record sales and automatically reduce available stock.
- Reject invalid input, duplicate product IDs, and sales exceeding available stock.
- View sales history with timestamps and historical prices.
- Calculate revenue, units sold, and gross profit.
- Rank best-selling products by units sold.
- Generate a chart of up to 10 products ranked by sales revenue.
- Save inventory and sales together in a JSON file.
- Reload saved data when the application starts.

## Requirements

The application was tested on Windows using Python 3.13.

External libraries:

- pandas: sales data processing and analysis.
- Matplotlib: sales chart generation.

The automated tests use Python's built-in unittest module.

## Installation

Clone the repository:

```bash
git clone https://github.com/daauudjookar63-tech/inventory-sales-tracker.git
```

Open the project folder:

```bash
cd inventory-sales-tracker
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

From the project folder, run:

```bash
python main.py
```

Enter a menu number when the application displays `Choose an option:`.

| Option | Action |
|---|---|
| 1 | View products |
| 2 | Add product |
| 3 | Find product |
| 4 | Restock product |
| 5 | View low stock |
| 6 | Record sale |
| 7 | View sales |
| 8 | Save data |
| 9 | Sales summary |
| 10 | Generate sales chart |
| 0 | Save and exit |

Product IDs are case-insensitive. For example, `p001` and `P001` refer to the same product.

Enter prices and quantities as whole numbers without currency symbols or separators. For example, enter `5000` for Rp 5,000.

Choose option `8` to save and continue, or option `0` to save and exit. Changes remain in memory until saved.

## Included Demo Data

The repository includes a saved demonstration containing three sales:

| Product | Units sold | Revenue | Gross profit | Remaining stock |
|---|---:|---:|---:|---:|
| P001 - Mineral Water | 3 | Rp 15,000 | Rp 6,000 | 7 |
| P002 - Coffee | 2 | Rp 16,000 | Rp 6,000 | 2 |
| P003 - Biscuits | 2 | Rp 8,000 | Rp 4,000 | 0 |

The included data produces this summary:

- Sales recorded: 3
- Units sold: 7
- Revenue: Rp 39,000
- Gross profit: Rp 16,000

These values change when additional sales or stock updates are made.

## Calculations and Rankings

For each sale:

```text
Revenue = Quantity × Unit selling price
Gross profit = Quantity × (Unit selling price − Unit cost)
```

Gross profit excludes other business expenses, such as rent and salaries.

The sales summary ranks best sellers by units sold, then revenue, then product ID.

The chart ranks products by revenue, then product ID. These rankings can produce different orders.

## Saving Data and Generating Charts

Inventory and sales are stored in:

```text
data/store_data.json
```

If the file is missing, the application starts with three sample products and no sales history.

Saving writes a temporary file first, then replaces the saved JSON file. If the application detects invalid saved data during startup, it displays an error and leaves the saved file unchanged.

Each sale stores the product name, selling price, and cost used when that sale was recorded. Later product price changes do not alter previous sale calculations.

Option `10` saves the chart to:

```text
charts/sales_by_product.png
```

Open the image in VS Code or an image viewer. Generate the chart again after recording additional sales to update it.

## Project Files

| File or folder | Purpose |
|---|---|
| `main.py` | Interactive menu and user input |
| `product.py` | Product validation and stock management |
| `inventory.py` | Product collection, search, and low-stock filtering |
| `transaction.py` | Shared transaction validation, date handling, and total calculation |
| `sales.py` | Sale records, gross profit, and sales management |
| `storage.py` | JSON saving and loading |
| `analytics.py` | Sales analysis and chart generation |
| `test_system.py` | 20 tests for inventory, sales, storage, and analytics |
| `test_inheritance.py` | 6 tests for inheritance and compatibility |
| `requirements.txt` | External dependencies |
| `data/` | Saved demonstration data |
| `charts/` | Generated sales chart |
| `evidence/` | Test results and screenshots |

## Programming Concepts

- **Classes and objects:** Products, inventory, transactions, sales, storage, and analytics are represented by classes.
- **Inheritance:** `Sale` extends `Transaction`, inherits total calculation, and adds product details and gross profit.
- **Encapsulation:** Stock is stored in `_stock`, exposed through a read-only property, and updated through validated methods.
- **Dictionaries:** Inventory products are indexed by product ID.
- **Lists:** Sales history and product results are stored as ordered collections.
- **Sets:** Duplicate sale IDs are detected when loading saved records.
- **Exceptions:** Invalid input and file errors are reported through user-facing messages.
- **Modularity:** Separate files organize the main responsibilities of the application.

## Automated Testing

Run both test files from the project folder:

```bash
python -m unittest -v test_system.py test_inheritance.py
```

The suite contains 26 test methods. The recorded run passed all 26 tests.

Tests cover:

- Product validation, stock updates, search, and duplicate IDs.
- Successful and rejected sales.
- Historical prices and sale ID generation.
- Saving, reloading, invalid saved data, and simulated save failures.
- Empty analytics, sales totals, rankings, and chart creation.
- Inherited behavior and compatibility with the existing JSON format.

Tests use fresh objects and temporary files. They do not change the application's saved demonstration data.

The recorded output is available in:

[evidence/test_results.txt](evidence/test_results.txt)

## Evidence

- [Automated tests](evidence/01_automated_tests.png)
- [Sales summary](evidence/02_sales_summary.png)
- [Insufficient-stock rejection](evidence/03_insufficient_stock.png)
- [Data reload](evidence/04_data_reload.png)
- [Sales revenue chart](charts/sales_by_product.png)

## Current Scope

This is a single-user command-line coursework application using local JSON storage. Concurrent use by multiple users is outside its current scope.

## Final Project Report

[Inventory and Sales Tracker — Final Project Report (PDF)](https://drive.google.com/file/d/1AbLGhZAQ8TGPj0Y3MGh1tJjEiN2rPoms/view)

The report covers the project specification, class and activity diagrams, implementation, test evidence, reflection, references, and AI use declaration.
