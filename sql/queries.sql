-- Named queries. Each block returns one result set.
-- definitions.md and olist/metrics.py use the same rules; tests/test_parity.py
-- fails when this file and the pandas path disagree.

-- name: kpi_orders
SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN order_status = 'delivered' THEN 1 ELSE 0 END) AS delivered_orders
FROM orders;

-- name: monthly_sales
SELECT
    substr(o.order_purchase_timestamp, 1, 7) AS purchase_month,
    ROUND(SUM(i.price), 2) AS item_revenue,
    ROUND(SUM(i.freight_value), 2) AS freight,
    COUNT(DISTINCT o.order_id) AS orders
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY purchase_month
ORDER BY purchase_month;

-- name: category_sales
SELECT
    COALESCE(t.product_category_name_english, p.product_category_name, 'Unknown') AS category,
    ROUND(SUM(i.price), 2) AS item_revenue,
    ROUND(SUM(i.freight_value), 2) AS freight,
    COUNT(*) AS items,
    COUNT(DISTINCT o.order_id) AS orders
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
JOIN products p ON p.product_id = i.product_id
LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY category
ORDER BY item_revenue DESC;

-- name: state_sales
SELECT
    c.customer_state,
    ROUND(SUM(i.price), 2) AS item_revenue,
    ROUND(SUM(i.freight_value), 2) AS freight,
    COUNT(DISTINCT o.order_id) AS orders
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY item_revenue DESC;

-- name: delivery_stats
SELECT
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN order_delivered_customer_date IS NULL THEN 1 ELSE 0 END) AS unknown_delivery_date,
    SUM(CASE WHEN order_delivered_customer_date IS NOT NULL THEN 1 ELSE 0 END) AS delivered_with_date,
    SUM(CASE
            WHEN order_delivered_customer_date IS NOT NULL
             AND date(order_delivered_customer_date) > date(order_estimated_delivery_date)
            THEN 1 ELSE 0 END) AS late_orders,
    SUM(CASE
            WHEN order_delivered_customer_date IS NOT NULL
             AND date(order_delivered_customer_date) = date(order_estimated_delivery_date)
            THEN 1 ELSE 0 END) AS on_time_orders,
    SUM(CASE
            WHEN order_delivered_customer_date IS NOT NULL
             AND date(order_delivered_customer_date) < date(order_estimated_delivery_date)
            THEN 1 ELSE 0 END) AS early_orders,
    AVG(CASE
            WHEN order_delivered_customer_date IS NOT NULL
            THEN julianday(date(order_delivered_customer_date)) - julianday(date(order_purchase_timestamp))
        END) AS avg_delivery_days
FROM orders
WHERE order_status = 'delivered';

-- name: late_by_state
SELECT
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS delivered,
    SUM(CASE WHEN date(o.order_delivered_customer_date) > date(o.order_estimated_delivery_date) THEN 1 ELSE 0 END) AS late,
    SUM(CASE WHEN date(o.order_delivered_customer_date) > date(o.order_estimated_delivery_date) THEN 1 ELSE 0 END) * 1.0
        / COUNT(DISTINCT o.order_id) AS late_rate,
    AVG(julianday(date(o.order_delivered_customer_date)) - julianday(date(o.order_purchase_timestamp))) AS avg_delivery_days
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state
ORDER BY c.customer_state;

-- name: repeat_customers
WITH per_customer AS (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS order_count
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
SELECT
    COUNT(*) AS unique_customers,
    SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) AS repeat_customers
FROM per_customer;

-- name: payment_mix
SELECT
    payment_type,
    COUNT(*) AS records,
    ROUND(SUM(payment_value), 2) AS value,
    SUM(payment_value) * 1.0 / SUM(SUM(payment_value)) OVER () AS value_share
FROM payments
GROUP BY payment_type
ORDER BY value DESC;

-- name: payment_crosscheck
SELECT
    ROUND((SELECT SUM(payment_value) FROM payments
           WHERE order_id IN (SELECT order_id FROM orders WHERE order_status = 'delivered')), 2) AS payment_value,
    ROUND((SELECT SUM(i.price + i.freight_value) FROM order_items i
           JOIN orders o ON o.order_id = i.order_id
           WHERE o.order_status = 'delivered'), 2) AS item_plus_freight;
