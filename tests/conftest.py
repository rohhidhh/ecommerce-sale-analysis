import pandas as pd
import pytest

from olist import clean, config


@pytest.fixture(scope="session")
def frames() -> dict[str, pd.DataFrame]:
    if config.missing_files():
        pytest.skip("Olist CSV files are not available")
    return clean.prepare()


@pytest.fixture
def tiny_tables() -> dict[str, pd.DataFrame]:
    """One valid row per table. Tests break one thing at a time."""
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2"],
            "customer_id": ["c1", "c2"],
            "order_status": ["delivered", "canceled"],
            "order_purchase_timestamp": ["2018-01-01 10:00:00", "2018-01-02 10:00:00"],
            "order_approved_at": ["2018-01-01 11:00:00", "2018-01-02 11:00:00"],
            "order_delivered_carrier_date": ["2018-01-03 10:00:00", "2018-01-04 10:00:00"],
            "order_delivered_customer_date": ["2018-01-10 10:00:00", None],
            "order_estimated_delivery_date": ["2018-01-15 00:00:00", "2018-01-15 00:00:00"],
        }
    )
    items = pd.DataFrame(
        {
            "order_id": ["o1"],
            "order_item_id": [1],
            "product_id": ["p1"],
            "seller_id": ["s1"],
            "shipping_limit_date": ["2018-01-05 00:00:00"],
            "price": [100.0],
            "freight_value": [10.0],
        }
    )
    payments = pd.DataFrame(
        {
            "order_id": ["o1"],
            "payment_sequential": [1],
            "payment_type": ["credit_card"],
            "payment_installments": [1],
            "payment_value": [110.0],
        }
    )
    reviews = pd.DataFrame(
        {
            "review_id": ["r1"],
            "order_id": ["o1"],
            "review_score": [5],
            "review_comment_title": [None],
            "review_comment_message": [None],
            "review_creation_date": ["2018-01-11 00:00:00"],
            "review_answer_timestamp": ["2018-01-12 00:00:00"],
        }
    )
    customers = pd.DataFrame(
        {
            "customer_id": ["c1", "c2"],
            "customer_unique_id": ["u1", "u2"],
            "customer_zip_code_prefix": [1000, 1000],
            "customer_city": ["sao paulo", "sao paulo"],
            "customer_state": ["SP", "SP"],
        }
    )
    products = pd.DataFrame(
        {
            "product_id": ["p1"],
            "product_category_name": ["health_beauty"],
        }
    )
    sellers = pd.DataFrame(
        {
            "seller_id": ["s1"],
            "seller_zip_code_prefix": [1000],
            "seller_city": ["sao paulo"],
            "seller_state": ["SP"],
        }
    )
    geolocation = pd.DataFrame(
        {
            "geolocation_zip_code_prefix": [1000],
            "geolocation_lat": [-23.5],
            "geolocation_lng": [-46.6],
            "geolocation_city": ["sao paulo"],
            "geolocation_state": ["SP"],
        }
    )
    translation = pd.DataFrame(
        {
            "product_category_name": ["health_beauty"],
            "product_category_name_english": ["health_beauty"],
        }
    )
    return {
        "orders": orders,
        "order_items": items,
        "payments": payments,
        "reviews": reviews,
        "customers": customers,
        "products": products,
        "sellers": sellers,
        "geolocation": geolocation,
        "category_translation": translation,
    }
