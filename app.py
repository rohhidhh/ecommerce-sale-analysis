"""Streamlit dashboard over the cleaned Olist tables.

Run with:
    streamlit run app.py
"""

import pandas as pd
import streamlit as st

from olist import load, metrics

st.set_page_config(page_title="Olist sales", layout="wide")


@st.cache_data
def read_data() -> dict[str, pd.DataFrame]:
    return load.load_processed()


frames = read_data()
sales = frames["sales"]
orders = frames["orders"]
customers = frames["customers"]

st.title("Olist e-commerce sales")
st.caption(
    "Revenue is item price on delivered orders. Freight is shown separately. "
    "Late rate uses delivered orders that have a delivery date."
)

months = sorted(sales["purchase_month"].unique())
month_range = st.sidebar.select_slider("Month range", options=months, value=(months[0], months[-1]))
states = st.sidebar.multiselect("Customer state", sorted(sales["customer_state"].dropna().unique()))
categories = st.sidebar.multiselect("Category", sorted(sales["category"].dropna().unique()))

in_months = sales["purchase_month"].between(month_range[0], month_range[1])
in_states = sales["customer_state"].isin(states) if states else True
in_categories = sales["category"].isin(categories) if categories else True
view = sales[in_months & in_states & in_categories]

if view.empty:
    st.warning("No delivered orders match these filters.")
    st.stop()

revenue = view["price"].sum()
freight = view["freight_value"].sum()
order_count = view["order_id"].nunique()

order_mask = (
    orders["purchase_month"].between(month_range[0], month_range[1])
    & orders["is_delivered"]
)
if states:
    order_mask &= orders["customer_id"].map(
        customers.set_index("customer_id")["customer_state"]
    ).isin(states)
delivery = metrics.delivery_stats(orders[order_mask])

left, middle, right, last = st.columns(4)
left.metric("Item revenue", f"R${revenue:,.2f}")
middle.metric("Freight", f"R${freight:,.2f}")
last.metric("Delivered orders", f"{order_count:,}")
right.metric("Late rate", f"{delivery['late_rate'] * 100:.2f}%")

st.caption(
    f"Late rate covers {delivery['delivered_with_date']:,} delivered orders with a delivery date. "
    f"{delivery['unknown_delivery_date']:,} delivered orders have no delivery date and are excluded."
)

monthly = metrics.monthly_sales(view)
st.subheader("Monthly item revenue")
st.line_chart(monthly, x="purchase_month", y="item_revenue")

columns = st.columns(2)
with columns[0]:
    st.subheader("Top 10 categories by item revenue")
    top = metrics.category_sales(view).head(10)
    st.bar_chart(top, x="category", y="item_revenue", horizontal=True)
with columns[1]:
    st.subheader("States by item revenue")
    top_states = metrics.state_sales(view).head(10)
    st.bar_chart(top_states, x="customer_state", y="item_revenue", horizontal=True)

st.subheader("Delivery performance, delivered orders with a delivery date")
results = metrics.delivery_result_counts(orders[order_mask])
st.bar_chart(results, x="delivery_result", y="orders")

with st.expander("Repeat customers and payment cross-check, current filters"):
    repeat = metrics.repeat_customers(orders[order_mask], customers)
    cross = metrics.payment_crosscheck(view, frames["payments"], orders)
    st.write(
        f"Repeat customers: {repeat['repeat_customers']:,} of {repeat['unique_customers']:,} "
        f"({repeat['repeat_rate'] * 100:.2f}%)."
    )
    st.write(
        f"Payment cross-check: payment_value R${cross['payment_value']:,.2f} against "
        f"item plus freight R${cross['item_plus_freight']:,.2f}, "
        f"a difference of R${cross['difference']:,.2f}."
    )
