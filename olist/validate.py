"""Data validation. Reports named checks and fails on critical problems.

Severity policy:
  error   - the dataset breaks a contract the analysis depends on
  warning - a known quirk of the Olist release; reported, not dropped silently
"""

from dataclasses import dataclass

import pandas as pd

from . import config, load


@dataclass
class Check:
    name: str
    failures: int
    severity: str = "error"
    detail: str = ""

    @property
    def status(self) -> str:
        return "PASS" if self.failures == 0 else self.severity.upper()


def _unique(df: pd.DataFrame, columns: list[str], name: str) -> Check:
    failures = int(len(df) - len(df.drop_duplicates(subset=columns)))
    return Check(name, failures, detail=", ".join(columns))


def _missing(df: pd.DataFrame, columns: list[str], name: str, severity="error") -> Check:
    failures = int(df[columns].isna().any(axis=1).sum())
    return Check(name, failures, severity, detail=", ".join(columns))


def _foreign(parent: pd.DataFrame, child: pd.DataFrame, key: str, name: str, severity="error") -> Check:
    orphans = ~child[key].isin(set(parent[key]))
    failures = int(orphans.sum())
    return Check(name, failures, severity, detail=f"{key} not found in parent")


def _unsorted_dates(df: pd.DataFrame, earlier: str, later: str, name: str) -> Check:
    both = df[earlier].notna() & df[later].notna()
    failures = int((df.loc[both, later] < df.loc[both, earlier]).sum())
    return Check(name, failures, "warning", detail=f"{later} < {earlier}")


def run(tables: dict[str, pd.DataFrame] | None = None) -> list[Check]:
    tables = tables or load.load_all()
    orders = load.parse_dates(tables["orders"], config.ORDER_DATE_COLS)
    items = tables["order_items"]
    payments = tables["payments"]
    reviews = tables["reviews"]
    customers = tables["customers"]
    products = tables["products"]
    sellers = tables["sellers"]

    checks = [
        Check("all nine datasets present", len(config.missing_files())),
        Check("orders has rows", 0 if len(orders) else 1),
        _unique(orders, ["order_id"], "orders.order_id unique"),
        _unique(customers, ["customer_id"], "customers.customer_id unique"),
        _unique(products, ["product_id"], "products.product_id unique"),
        _unique(sellers, ["seller_id"], "sellers.seller_id unique"),
        _unique(items, ["order_id", "order_item_id"], "order_items.(order_id, order_item_id) unique"),
        _unique(payments, ["order_id", "payment_sequential"], "payments.(order_id, payment_sequential) unique"),
        _unique(reviews, ["review_id", "order_id"], "reviews.(review_id, order_id) unique"),
        Check(
            "review_id reused across different orders",
            int(reviews.duplicated("review_id", keep=False).sum()),
            "warning",
            detail="review text copied across orders in the source data",
        ),
        _missing(orders, ["order_id", "customer_id", "order_status", "order_purchase_timestamp"], "orders required columns"),
        _missing(items, ["order_id", "order_item_id", "product_id", "price", "freight_value"], "order_items required columns"),
        _missing(payments, ["order_id", "payment_value"], "payments required columns"),
        Check(
            "order_status domain",
            int((~orders["order_status"].isin(config.ORDER_STATUSES)).sum()),
            "error",
            detail=f"allowed: {sorted(config.ORDER_STATUSES)}",
        ),
        _foreign(orders, items, "order_id", "order_items.order_id exists in orders"),
        _foreign(orders, payments, "order_id", "payments.order_id exists in orders"),
        _foreign(customers, orders, "customer_id", "orders.customer_id exists in customers"),
        _foreign(products, items, "product_id", "order_items.product_id exists in products", "warning"),
        _foreign(sellers, items, "seller_id", "order_items.seller_id exists in sellers"),
        _foreign(orders, reviews, "order_id", "reviews.order_id exists in orders", "warning"),
        Check(
            "item price and freight non-negative",
            int(((items["price"] < 0) | (items["freight_value"] < 0)).sum()),
        ),
        Check("payment values non-negative", int((payments["payment_value"] < 0).sum())),
        _unsorted_dates(orders, "order_purchase_timestamp", "order_approved_at", "purchase <= approved"),
        _unsorted_dates(orders, "order_purchase_timestamp", "order_delivered_carrier_date", "purchase <= carrier"),
        _unsorted_dates(orders, "order_purchase_timestamp", "order_delivered_customer_date", "purchase <= delivered"),
        _unsorted_dates(orders, "order_purchase_timestamp", "order_estimated_delivery_date", "purchase <= estimated"),
        Check(
            "delivered orders missing customer delivery date",
            int(
                (
                    (orders["order_status"] == "delivered")
                    & orders["order_delivered_customer_date"].isna()
                ).sum()
            ),
            "warning",
            detail="reported as delivery status Unknown",
        ),
        Check(
            "non-delivered orders with a customer delivery date",
            int(
                (
                    (orders["order_status"] != "delivered")
                    & orders["order_delivered_customer_date"].notna()
                ).sum()
            ),
            "warning",
            detail="excluded from delivery metrics",
        ),
        Check(
            "products without a category",
            int(products["product_category_name"].isna().sum()),
            "warning",
            detail="reported as category Unknown",
        ),
        Check(
            "categories missing from translation",
            int(
                (
                    ~products["product_category_name"].dropna().isin(
                        tables["category_translation"]["product_category_name"]
                    )
                ).sum()
            ),
            "warning",
        ),
        Check(
            "customer zip prefixes missing from geolocation",
            int((~customers["customer_zip_code_prefix"].isin(tables["geolocation"]["geolocation_zip_code_prefix"])).sum()),
            "warning",
        ),
        Check(
            "seller zip prefixes missing from geolocation",
            int((~sellers["seller_zip_code_prefix"].isin(tables["geolocation"]["geolocation_zip_code_prefix"])).sum()),
            "warning",
        ),
    ]
    return checks


def errors(checks: list[Check]) -> list[Check]:
    return [c for c in checks if c.failures > 0 and c.severity == "error"]


def to_markdown(checks: list[Check]) -> str:
    lines = ["| Check | Status | Failed rows | Detail |", "|---|---|---|---|"]
    for c in checks:
        lines.append(f"| {c.name} | {c.status} | {c.failures} | {c.detail} |")
    return "\n".join(lines) + "\n"


def write_report(checks: list[Check]) -> None:
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = config.REPORTS_DIR / "validation.md"
    header = "# Data validation\n\nGenerated by `olist.validate`. Warnings are known Olist quirks.\n\n"
    path.write_text(header + to_markdown(checks), encoding="utf-8")
