import pandas as pd

from olist import clean


def orders_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_id": ["o_late", "o_early", "o_same", "o_unknown", "o_canceled", "o_shipped"],
            "customer_id": ["c1", "c2", "c3", "c4", "c5", "c6"],
            "order_status": ["delivered", "delivered", "delivered", "delivered", "canceled", "shipped"],
            "order_purchase_timestamp": ["2018-01-01 10:00:00"] * 3 + ["2018-01-01 10:00:00"] * 3,
            "order_approved_at": ["2018-01-01 10:00:00"] * 6,
            "order_delivered_carrier_date": ["2018-01-02 10:00:00"] * 6,
            "order_delivered_customer_date": [
                "2018-01-20 10:00:00",
                "2018-01-05 10:00:00",
                "2018-01-10 10:00:00",
                None,
                "2018-01-08 10:00:00",
                None,
            ],
            "order_estimated_delivery_date": ["2018-01-10 00:00:00"] * 6,
        }
    )


def test_missing_delivery_date_is_unknown_never_on_time():
    cleaned = clean.clean_orders(orders_frame()).set_index("order_id")
    assert cleaned.loc["o_unknown", "delivery_result"] == "Unknown"
    assert cleaned.loc["o_same", "delivery_result"] == "On Time"
    assert cleaned.loc["o_late", "delivery_result"] == "Late"
    assert cleaned.loc["o_early", "delivery_result"] == "Early"


def test_non_delivered_orders_are_not_delivery_results():
    cleaned = clean.clean_orders(orders_frame()).set_index("order_id")
    assert cleaned.loc["o_canceled", "delivery_result"] == "Not delivered"
    assert cleaned.loc["o_shipped", "delivery_result"] == "Not delivered"
    assert not bool(cleaned.loc["o_canceled", "is_delivered"])


def test_sales_keeps_delivered_item_lines_only():
    tables = {
        "orders": orders_frame(),
        "order_items": pd.DataFrame(
            {
                "order_id": ["o_late", "o_canceled"],
                "order_item_id": [1, 1],
                "product_id": ["p1", "p2"],
                "seller_id": ["s1", "s2"],
                "shipping_limit_date": ["2018-01-02 00:00:00"] * 2,
                "price": [100.0, 999.0],
                "freight_value": [10.0, 99.0],
            }
        ),
        "customers": pd.DataFrame(
            {
                "customer_id": ["c1", "c2", "c3", "c4", "c5", "c6"],
                "customer_unique_id": ["u1", "u2", "u3", "u4", "u5", "u6"],
                "customer_state": ["SP"] * 6,
            }
        ),
        "products": pd.DataFrame(
            {"product_id": ["p1", "p2"], "product_category_name": ["health_beauty", "toys"]}
        ),
        "category_translation": pd.DataFrame(
            {
                "product_category_name": ["health_beauty"],
                "product_category_name_english": ["health_beauty"],
            }
        ),
    }
    cleaned = clean.clean_orders(tables["orders"])
    sales = clean.build_sales(
        cleaned,
        tables["order_items"],
        tables["customers"],
        tables["products"],
        tables["category_translation"],
    )
    assert list(sales["order_id"]) == ["o_late"]
    assert sales["price"].sum() == 100.0
    assert sales["freight_value"].sum() == 10.0
    assert sales.loc[0, "category"] == "health_beauty"
