"""Metric definitions. Every number in the project comes from here.

The SQL in sql/queries.sql repeats these definitions row for row, and
tests/test_parity.py fails when the two paths disagree.

Definitions:
  revenue        sum of order_items.price for delivered orders. Freight is
                 reported separately and never added to revenue.
  delivered      order_status = 'delivered'.
  late order     delivered with a customer delivery date where that date is
                 after the estimated delivery date.
  late rate      late orders / delivered orders that have a delivery date.
  delivery days  delivered_customer_date - purchase_timestamp, delivered
                 orders that have a delivery date.
"""

import pandas as pd


def monthly_sales(sales: pd.DataFrame) -> pd.DataFrame:
    out = (
        sales.groupby("purchase_month")
        .agg(
            item_revenue=("price", "sum"),
            freight=("freight_value", "sum"),
            orders=("order_id", "nunique"),
        )
        .reset_index()
        .sort_values("purchase_month")
    )
    return out


def category_sales(sales: pd.DataFrame) -> pd.DataFrame:
    return (
        sales.groupby("category")
        .agg(
            item_revenue=("price", "sum"),
            freight=("freight_value", "sum"),
            items=("price", "size"),
            orders=("order_id", "nunique"),
        )
        .reset_index()
        .sort_values("item_revenue", ascending=False)
    )


def state_sales(sales: pd.DataFrame) -> pd.DataFrame:
    return (
        sales.groupby("customer_state")
        .agg(
            item_revenue=("price", "sum"),
            freight=("freight_value", "sum"),
            orders=("order_id", "nunique"),
        )
        .reset_index()
        .sort_values("item_revenue", ascending=False)
    )


def delivery_stats(orders: pd.DataFrame) -> dict:
    delivered = orders[orders["is_delivered"]]
    dated = delivered[delivered["order_delivered_customer_date"].notna()]
    late = int((dated["delay_days"] > 0).sum())
    return {
        "delivered_orders": int(len(delivered)),
        "delivered_with_date": int(len(dated)),
        "unknown_delivery_date": int(delivered["order_delivered_customer_date"].isna().sum()),
        "late_orders": late,
        "late_rate": late / len(dated) if len(dated) else 0.0,
        "on_time_orders": int((dated["delay_days"] == 0).sum()),
        "early_orders": int((dated["delay_days"] < 0).sum()),
        "avg_delivery_days": float(dated["delivery_days"].mean()) if len(dated) else 0.0,
        "median_delivery_days": float(dated["delivery_days"].median()) if len(dated) else 0.0,
    }


def delivery_by_state(orders: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    dated = orders[
        orders["is_delivered"] & orders["order_delivered_customer_date"].notna()
    ].merge(
        customers[["customer_id", "customer_state"]], on="customer_id", how="left"
    )
    out = (
        dated.groupby("customer_state")
        .agg(
            delivered=("order_id", "nunique"),
            late=("delay_days", lambda s: int((s > 0).sum())),
            avg_delivery_days=("delivery_days", "mean"),
        )
        .reset_index()
    )
    out["late_rate"] = out["late"] / out["delivered"]
    return out.sort_values("late_rate", ascending=False)


def delivery_result_counts(orders: pd.DataFrame) -> pd.DataFrame:
    delivered = orders[orders["is_delivered"]]
    out = (
        delivered["delivery_result"]
        .value_counts()
        .rename_axis("delivery_result")
        .reset_index(name="orders")
    )
    return out


def repeat_customers(orders: pd.DataFrame, customers: pd.DataFrame) -> dict:
    per_customer = (
        orders[["order_id", "customer_id"]]
        .merge(customers[["customer_id", "customer_unique_id"]], on="customer_id")
        .groupby("customer_unique_id")["order_id"]
        .nunique()
    )
    total = int(len(per_customer))
    repeat = int((per_customer > 1).sum())
    return {
        "unique_customers": total,
        "repeat_customers": repeat,
        "repeat_rate": repeat / total if total else 0.0,
    }


def payment_mix(payments: pd.DataFrame) -> pd.DataFrame:
    out = (
        payments.groupby("payment_type")
        .agg(records=("payment_value", "size"), value=("payment_value", "sum"))
        .reset_index()
        .sort_values("value", ascending=False)
    )
    out["value_share"] = out["value"] / out["value"].sum()
    return out


def payment_crosscheck(
    sales: pd.DataFrame, payments: pd.DataFrame, orders: pd.DataFrame
) -> dict:
    """Compare item price + freight with payment_value on delivered orders."""
    delivered_ids = set(orders.loc[orders["is_delivered"], "order_id"])
    paid = payments[payments["order_id"].isin(delivered_ids)]["payment_value"].sum()
    items = sales["price"].sum() + sales["freight_value"].sum()
    return {
        "item_plus_freight": float(items),
        "payment_value": float(paid),
        "difference": float(paid - items),
        "difference_share": float((paid - items) / items) if items else 0.0,
    }


def summary(orders: pd.DataFrame, sales: pd.DataFrame, customers: pd.DataFrame) -> dict:
    out = {
        "total_orders": int(orders["order_id"].nunique()),
        "delivered_orders": int(orders["is_delivered"].sum()),
        "item_revenue": float(sales["price"].sum()),
        "freight": float(sales["freight_value"].sum()),
        "revenue_orders": int(sales["order_id"].nunique()),
        "item_lines": int(len(sales)),
    }
    out["avg_item_revenue_per_order"] = (
        out["item_revenue"] / out["revenue_orders"] if out["revenue_orders"] else 0.0
    )
    out.update(delivery_stats(orders))
    out.update(repeat_customers(orders, customers))
    monthly = monthly_sales(sales)
    peak = monthly.loc[monthly["item_revenue"].idxmax()]
    out["peak_month"] = peak["purchase_month"]
    out["peak_month_revenue"] = float(peak["item_revenue"])
    out["peak_month_orders"] = int(peak["orders"])
    quiet = monthly[monthly["orders"] < 100]
    out["quiet_months"] = list(quiet["purchase_month"])
    return out
