import pandas as pd
import pytest

from olist import metrics


@pytest.fixture
def sales() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_id": ["o1", "o1", "o2"],
            "order_item_id": [1, 2, 1],
            "product_id": ["p1", "p2", "p3"],
            "seller_id": ["s1", "s1", "s2"],
            "price": [100.0, 50.0, 200.0],
            "freight_value": [10.0, 5.0, 20.0],
            "purchase_month": ["2018-01", "2018-01", "2018-02"],
            "customer_state": ["SP", "SP", "RJ"],
            "category": ["A", "B", "A"],
        }
    )


def test_monthly_sales(sales):
    monthly = metrics.monthly_sales(sales).set_index("purchase_month")
    assert monthly.loc["2018-01", "item_revenue"] == 150.0
    assert monthly.loc["2018-01", "freight"] == 15.0
    assert monthly.loc["2018-01", "orders"] == 1
    assert monthly.loc["2018-02", "item_revenue"] == 200.0


def test_category_sales_reports_freight_separately(sales):
    categories = metrics.category_sales(sales).set_index("category")
    assert categories.loc["A", "item_revenue"] == 300.0
    assert categories.loc["A", "freight"] == 30.0
    assert categories.loc["A", "orders"] == 2


def test_state_sales(sales):
    states = metrics.state_sales(sales).set_index("customer_state")
    assert states.loc["SP", "item_revenue"] == 150.0
    assert states.loc["RJ", "orders"] == 1


def delivery_orders() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3", "o4"],
            "customer_id": ["c1", "c2", "c3", "c4"],
            "is_delivered": [True, True, True, False],
            "order_delivered_customer_date": pd.to_datetime(
                ["2018-01-10", "2018-01-20", pd.NaT, "2018-01-15"]
            ),
            "delay_days": [0, 10, None, None],
            "delivery_days": [9, 19, None, 14],
            "delivery_result": ["On Time", "Late", "Unknown", "Not delivered"],
            "purchase_month": ["2018-01"] * 4,
        }
    )


def test_late_rate_uses_dated_delivered_orders_only():
    stats = metrics.delivery_stats(delivery_orders())
    assert stats["delivered_orders"] == 3
    assert stats["delivered_with_date"] == 2
    assert stats["unknown_delivery_date"] == 1
    assert stats["late_orders"] == 1
    assert stats["late_rate"] == pytest.approx(0.5)
    assert stats["avg_delivery_days"] == pytest.approx(14.0)


def test_repeat_customers():
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3"],
            "customer_id": ["c1", "c2", "c3"],
        }
    )
    customers = pd.DataFrame(
        {
            "customer_id": ["c1", "c2", "c3"],
            "customer_unique_id": ["u1", "u1", "u2"],
        }
    )
    result = metrics.repeat_customers(orders, customers)
    assert result == {
        "unique_customers": 2,
        "repeat_customers": 1,
        "repeat_rate": 0.5,
    }


def test_payment_crosscheck_reports_the_gap(sales):
    payments = pd.DataFrame({"order_id": ["o1", "o1", "o2"], "payment_value": [120.0, 60.0, 210.0]})
    orders = pd.DataFrame({"order_id": ["o1", "o2"], "is_delivered": [True, True]})
    result = metrics.payment_crosscheck(sales, payments, orders)
    assert result["item_plus_freight"] == pytest.approx(385.0)
    assert result["payment_value"] == pytest.approx(390.0)
    assert result["difference"] == pytest.approx(5.0)


def test_summary_picks_the_peak_month(sales):
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2"],
            "customer_id": ["c1", "c2"],
            "is_delivered": [True, True],
            "order_delivered_customer_date": pd.to_datetime(["2018-01-10", "2018-02-10"]),
            "delay_days": [-5, 0],
            "delivery_days": [9, 40],
            "purchase_month": ["2018-01", "2018-02"],
        }
    )
    customers = pd.DataFrame({"customer_id": ["c1", "c2"], "customer_unique_id": ["u1", "u2"]})
    result = metrics.summary(orders, sales, customers)
    assert result["peak_month"] == "2018-02"
    assert result["peak_month_revenue"] == 200.0
    assert result["item_revenue"] == 350.0
