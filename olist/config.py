"""Single source of truth for paths and dataset file names."""

import os
from pathlib import Path

DATA_DIR = Path(os.environ.get("OLIST_DATA_DIR", "data/raw"))
PROCESSED_DIR = Path(os.environ.get("OLIST_PROCESSED_DIR", "data/processed"))
DB_PATH = Path(os.environ.get("OLIST_DB_PATH", "data/olist.sqlite"))
REPORTS_DIR = Path("reports")
IMAGES_DIR = Path("images")

FILES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

ORDER_STATUSES = {
    "approved",
    "canceled",
    "created",
    "delivered",
    "invoiced",
    "processing",
    "shipped",
    "unavailable",
}

ORDER_DATE_COLS = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]


def data_file(name: str) -> Path:
    """Return the path for a dataset, accepting a .zip next to the .csv name."""
    path = DATA_DIR / FILES[name]
    if path.exists():
        return path
    zipped = path.with_name(path.name + ".zip")
    if zipped.exists():
        return zipped
    raise FileNotFoundError(f"{name}: expected {path} or {zipped}")


def missing_files() -> list[str]:
    missing = []
    for name in FILES:
        try:
            data_file(name)
        except FileNotFoundError:
            missing.append(FILES[name])
    return missing
