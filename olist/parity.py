"""Check that the SQL and pandas paths return the same numbers."""

import numpy as np
import pandas as pd

from . import metrics, sql


def _frame_problems(name, pandas_frame, sql_frame, keys, tolerance=0.011):
    left = pandas_frame.sort_values(keys).reset_index(drop=True)
    right = sql_frame.sort_values(keys).reset_index(drop=True)
    if len(left) != len(right):
        return [f"{name}: pandas {len(left)} rows, SQL {len(right)} rows"]
    problems = []
    for column in left.columns:
        if column not in right.columns:
            problems.append(f"{name}: SQL is missing column {column}")
            continue
        if column in keys:
            same = left[column].astype(str).equals(right[column].astype(str))
        elif pd.api.types.is_numeric_dtype(left[column]):
            same = np.allclose(
                left[column].astype(float),
                right[column].astype(float),
                atol=tolerance,
                rtol=0,
                equal_nan=True,
            )
        else:
            same = left[column].astype(str).equals(right[column].astype(str))
        if not same:
            problems.append(f"{name}: column {column} differs")
    return problems


def compare(frames: dict[str, pd.DataFrame], db_path=None) -> list[str]:
    orders, sales, customers, payments = (
        frames["orders"],
        frames["sales"],
        frames["customers"],
        frames["payments"],
    )
    result = sql.run(db_path)
    summary = metrics.summary(orders, sales, customers)
    delivery = metrics.delivery_stats(orders)
    repeat = metrics.repeat_customers(orders, customers)
    cross = metrics.payment_crosscheck(sales, payments, orders)

    problems = []

    kpi = result["kpi_orders"].iloc[0]
    if int(kpi["total_orders"]) != summary["total_orders"]:
        problems.append("kpi_orders: total_orders differs")
    if int(kpi["delivered_orders"]) != summary["delivered_orders"]:
        problems.append("kpi_orders: delivered_orders differs")

    problems += _frame_problems(
        "monthly_sales",
        metrics.monthly_sales(sales),
        result["monthly_sales"],
        ["purchase_month"],
    )
    problems += _frame_problems(
        "category_sales",
        metrics.category_sales(sales),
        result["category_sales"],
        ["category"],
    )
    problems += _frame_problems(
        "state_sales",
        metrics.state_sales(sales),
        result["state_sales"],
        ["customer_state"],
    )
    problems += _frame_problems(
        "late_by_state",
        metrics.delivery_by_state(orders, customers),
        result["late_by_state"],
        ["customer_state"],
        tolerance=1e-6,
    )

    sql_delivery = result["delivery_stats"].iloc[0]
    for our, theirs in [
        ("delivered_orders", "delivered_orders"),
        ("unknown_delivery_date", "unknown_delivery_date"),
        ("delivered_with_date", "delivered_with_date"),
        ("late_orders", "late_orders"),
        ("on_time_orders", "on_time_orders"),
        ("early_orders", "early_orders"),
        ("avg_delivery_days", "avg_delivery_days"),
    ]:
        if not np.isclose(delivery[our], float(sql_delivery[theirs]), atol=1e-6):
            problems.append(f"delivery_stats: {our} differs")

    sql_repeat = result["repeat_customers"].iloc[0]
    if int(sql_repeat["unique_customers"]) != repeat["unique_customers"]:
        problems.append("repeat_customers: unique_customers differs")
    if int(sql_repeat["repeat_customers"]) != repeat["repeat_customers"]:
        problems.append("repeat_customers: repeat_customers differs")

    problems += _frame_problems(
        "payment_mix",
        metrics.payment_mix(payments),
        result["payment_mix"],
        ["payment_type"],
    )

    sql_cross = result["payment_crosscheck"].iloc[0]
    if not np.isclose(float(sql_cross["payment_value"]), cross["payment_value"], atol=0.011):
        problems.append("payment_crosscheck: payment_value differs")
    if not np.isclose(float(sql_cross["item_plus_freight"]), cross["item_plus_freight"], atol=0.011):
        problems.append("payment_crosscheck: item_plus_freight differs")

    return problems
