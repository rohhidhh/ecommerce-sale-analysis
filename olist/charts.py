"""Write the chart images the README links to."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from . import config, metrics


def _save(fig, name: str) -> None:
    config.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(config.IMAGES_DIR / name, dpi=120)
    plt.close(fig)


def monthly_revenue(sales: pd.DataFrame) -> None:
    monthly = metrics.monthly_sales(sales)
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(monthly["purchase_month"], monthly["item_revenue"], marker="o")
    ax.set_title("Monthly item revenue, delivered orders")
    ax.set_xlabel("Month")
    ax.set_ylabel("Item revenue (R$)")
    ax.tick_params(axis="x", rotation=60)
    ax.grid(True, alpha=0.3)
    _save(fig, "monthly_revenue.png")


def top_categories(sales: pd.DataFrame) -> None:
    top = metrics.category_sales(sales).head(10).sort_values("item_revenue")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(top["category"], top["item_revenue"])
    ax.set_title("Top 10 categories by item revenue, delivered orders")
    ax.set_xlabel("Item revenue (R$)")
    _save(fig, "top_categories.png")


def delivery_performance(orders: pd.DataFrame) -> None:
    counts = metrics.delivery_result_counts(orders).sort_values("delivery_result")
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(counts["delivery_result"], counts["orders"])
    ax.bar_label(bars, fmt="{:,.0f}")
    ax.set_title("Delivery performance, delivered orders with a delivery date")
    ax.set_ylabel("Orders")
    _save(fig, "delivery_performance.png")


def late_by_state(orders: pd.DataFrame, customers: pd.DataFrame) -> None:
    by_state = metrics.delivery_by_state(orders, customers)
    by_state = by_state[by_state["delivered"] >= 100].head(10).sort_values("late_rate")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(by_state["customer_state"], by_state["late_rate"] * 100)
    ax.set_title("Late delivery rate by state, states with 100 or more delivered orders")
    ax.set_xlabel("Late orders (%)")
    _save(fig, "late_by_state.png")


def write_all(frames: dict[str, pd.DataFrame]) -> None:
    monthly_revenue(frames["sales"])
    top_categories(frames["sales"])
    delivery_performance(frames["orders"])
    late_by_state(frames["orders"], frames["customers"])
