"""Build the cleaned tables the analysis and the dashboard both read."""

import numpy as np
import pandas as pd

from . import config, load


def clean_orders(orders: pd.DataFrame) -> pd.DataFrame:
    orders = load.parse_dates(orders, config.ORDER_DATE_COLS).copy()
    delivered = orders["order_delivered_customer_date"].dt.normalize()
    estimated = orders["order_estimated_delivery_date"].dt.normalize()
    purchased = orders["order_purchase_timestamp"].dt.normalize()

    orders["is_delivered"] = orders["order_status"].eq("delivered")
    orders["purchase_month"] = orders["order_purchase_timestamp"].dt.strftime("%Y-%m")
    # Calendar-day differences, so SQL and pandas agree without rounding surprises.
    orders["delivery_days"] = (delivered - purchased).dt.days
    orders["delay_days"] = (delivered - estimated).dt.days
    # A missing delivery date is Unknown. Only delivered orders count for delivery metrics.
    orders["delivery_result"] = np.select(
        [
            ~orders["is_delivered"],
            delivered.isna(),
            orders["delay_days"] > 0,
            orders["delay_days"] < 0,
        ],
        ["Not delivered", "Unknown", "Late", "Early"],
        default="On Time",
    )
    return orders


def build_sales(
    orders: pd.DataFrame,
    items: pd.DataFrame,
    customers: pd.DataFrame,
    products: pd.DataFrame,
    translation: pd.DataFrame,
) -> pd.DataFrame:
    """One row per item line of a delivered order. The single revenue grain."""
    translation = translation.rename(
        columns={
            "product_category_name": "category_pt",
            "product_category_name_english": "category",
        }
    )
    sales = items.merge(
        products[["product_id", "product_category_name"]].rename(
            columns={"product_category_name": "category_pt"}
        ),
        on="product_id",
        how="left",
    )
    sales = sales.merge(translation, on="category_pt", how="left")
    sales["category"] = sales["category"].fillna(sales["category_pt"]).fillna("Unknown")
    sales = sales.merge(
        orders[["order_id", "is_delivered", "purchase_month", "customer_id"]],
        on="order_id",
        how="left",
    )
    sales = sales.merge(
        customers[["customer_id", "customer_state"]], on="customer_id", how="left"
    )
    sales = sales[sales["is_delivered"]].copy()
    return sales[
        [
            "order_id",
            "order_item_id",
            "product_id",
            "seller_id",
            "price",
            "freight_value",
            "purchase_month",
            "customer_state",
            "category",
        ]
    ]


def prepare(tables: dict[str, pd.DataFrame] | None = None) -> dict[str, pd.DataFrame]:
    tables = tables or load.load_all()
    orders = clean_orders(tables["orders"])
    return {
        "orders": orders,
        "order_items": tables["order_items"],
        "sales": build_sales(
            orders,
            tables["order_items"],
            tables["customers"],
            tables["products"],
            tables["category_translation"],
        ),
        "customers": tables["customers"],
        "products": tables["products"],
        "sellers": tables["sellers"],
        "payments": tables["payments"],
        "reviews": tables["reviews"],
        "category_translation": tables["category_translation"],
        "geolocation": tables["geolocation"],
    }


def build(tables: dict[str, pd.DataFrame] | None = None) -> dict[str, pd.DataFrame]:
    frames = prepare(tables)
    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for name, frame in frames.items():
        frame.to_parquet(config.PROCESSED_DIR / f"{name}.parquet", index=False)
    return frames
