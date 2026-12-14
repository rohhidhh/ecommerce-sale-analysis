import pandas as pd

from olist import validate


def by_name(checks):
    return {check.name: check for check in checks}


def test_valid_fixture_has_no_errors(tiny_tables):
    checks = validate.run(tiny_tables)
    assert validate.errors(checks) == []
    assert sum(check.failures for check in checks) == 0


def test_duplicate_order_id_is_an_error(tiny_tables):
    tiny_tables["orders"] = pd.concat([tiny_tables["orders"], tiny_tables["orders"].iloc[[0]]])
    checks = by_name(validate.run(tiny_tables))
    assert checks["orders.order_id unique"].failures == 1
    assert checks["orders.order_id unique"].severity == "error"


def test_orphan_item_is_an_error(tiny_tables):
    tiny_tables["order_items"].loc[0, "order_id"] = "missing"
    checks = by_name(validate.run(tiny_tables))
    assert checks["order_items.order_id exists in orders"].failures == 1


def test_unknown_order_status_is_an_error(tiny_tables):
    tiny_tables["orders"].loc[0, "order_status"] = "shipped_elsewhere"
    checks = by_name(validate.run(tiny_tables))
    assert checks["order_status domain"].failures == 1


def test_negative_price_is_an_error(tiny_tables):
    tiny_tables["order_items"].loc[0, "price"] = -1.0
    checks = by_name(validate.run(tiny_tables))
    assert checks["item price and freight non-negative"].failures == 1


def test_carrier_before_purchase_is_a_warning(tiny_tables):
    tiny_tables["orders"].loc[0, "order_delivered_carrier_date"] = "2017-12-31 10:00:00"
    checks = by_name(validate.run(tiny_tables))
    check = checks["purchase <= carrier"]
    assert check.failures == 1
    assert check.severity == "warning"
    assert validate.errors(validate.run(tiny_tables)) == []


def test_delivered_without_date_is_a_warning(tiny_tables):
    tiny_tables["orders"].loc[0, "order_delivered_customer_date"] = None
    checks = by_name(validate.run(tiny_tables))
    check = checks["delivered orders missing customer delivery date"]
    assert check.failures == 1
    assert check.severity == "warning"


def test_review_id_reuse_is_reported(tiny_tables):
    extra = tiny_tables["reviews"].copy()
    extra["order_id"] = "o2"
    tiny_tables["reviews"] = pd.concat([tiny_tables["reviews"], extra])
    checks = by_name(validate.run(tiny_tables))
    assert checks["review_id reused across different orders"].failures == 2
    assert checks["reviews.(review_id, order_id) unique"].failures == 0
