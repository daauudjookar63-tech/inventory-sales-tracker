from pathlib import Path

import pandas as pd
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter


class SalesAnalytics:
    """Calculate sales summaries and generate a revenue chart."""

    def __init__(self, sales_manager):
        self._sales_manager = sales_manager

    def sales_dataframe(self):
        columns = [
            "sale_id",
            "product_id",
            "product_name",
            "quantity",
            "unit_price",
            "unit_cost",
            "date",
        ]

        records = [
            sale.to_dict()
            for sale in self._sales_manager.view_sales()
        ]

        frame = pd.DataFrame(records, columns=columns)

        frame["revenue"] = (
            frame["quantity"] * frame["unit_price"]
        )

        frame["gross_profit"] = frame["quantity"] * (
            frame["unit_price"] - frame["unit_cost"]
        )

        return frame

    def sales_summary(self):
        frame = self.sales_dataframe()

        return {
            "sales_count": len(frame),
            "units_sold": int(frame["quantity"].sum()),
            "revenue": int(frame["revenue"].sum()),
            "gross_profit": int(frame["gross_profit"].sum()),
        }

    def product_summary(self):
        frame = self.sales_dataframe()

        if frame.empty:
            return pd.DataFrame(columns=[
                "product_id",
                "product_name",
                "quantity",
                "revenue",
                "gross_profit",
            ])

        return frame.groupby(
            "product_id",
            as_index=False
        ).agg(
            product_name=("product_name", "last"),
            quantity=("quantity", "sum"),
            revenue=("revenue", "sum"),
            gross_profit=("gross_profit", "sum"),
        )

    def best_sellers(self, limit=5):
        if type(limit) is not int or limit <= 0:
            raise ValueError("Limit must be a positive integer.")

        return self.product_summary().sort_values(
            ["quantity", "revenue", "product_id"],
            ascending=[False, False, True]
        ).head(limit)

    def generate_chart(self, output_path):
        products = self.product_summary()

        if products.empty:
            return None

        products = products.sort_values(
            ["revenue", "product_id"],
            ascending=[False, True]
        ).head(10)

        output_path = Path(output_path)
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        labels = [
            f"{row.product_id} - {row.product_name}"
            for row in products.itertuples()
        ]

        figure, axes = plt.subplots(figsize=(10, 6))

        try:
            bars = axes.barh(
                labels,
                products["revenue"],
                color="#167d9a"
            )

            axes.invert_yaxis()

            axes.set_title(
                "Top products by sales revenue (up to 10)"
            )

            axes.set_xlabel("Revenue (IDR)")

            axes.xaxis.set_major_formatter(
                FuncFormatter(
                    lambda value, position: f"{value:,.0f}"
                )
            )

            axes.set_xlim(
                0,
                products["revenue"].max() * 1.3
            )

            axes.set_axisbelow(True)
            axes.grid(axis="x", alpha=0.2)

            axes.bar_label(
                bars,
                labels=[
                    f"Rp {value:,.0f}"
                    for value in products["revenue"]
                ],
                padding=4
            )

            figure.tight_layout()

            figure.savefig(
                output_path,
                dpi=160,
                bbox_inches="tight"
            )

        finally:
            plt.close(figure)

        return output_path