use ecommerce_sales
show tables
select * from olist_orders_dataset

SELECT
    DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS month,
    COUNT(order_id) AS total_orders
FROM olist_orders_dataset
GROUP BY month
ORDER BY month;

rename table rtle to orders
describe orders
select * from orders
limit 5

SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    ROUND(SUM(p.payment_value), 2) AS monthly_revenue
FROM orders o
JOIN order_payments p
    ON o.order_id = p.order_id
GROUP BY month
ORDER BY month;

describe order_products
describe orders_items


SELECT
    p.product_id,
    p.product_category_name,
    ROUND(SUM(oi.price), 2) AS total_revenue
FROM order_products p
JOIN orders_items oi
    ON p.product_id = oi.product_id
GROUP BY
    p.product_id,
    p.product_category_name
ORDER BY total_revenue DESC
LIMIT 10;

SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    ROUND(SUM(p.payment_value), 2) AS monthly_revenue
FROM orders o
JOIN order_payments p
    ON o.order_id = p.order_id
GROUP BY month
ORDER BY month;
 
 SELECT
    p.product_category_name,
    ROUND(SUM(oi.price), 2) AS total_revenue
FROM order_products p
JOIN orders_items oi
    ON p.product_id = oi.product_id
GROUP BY
    p.product_category_name
ORDER BY total_revenue DESC
LIMIT 10;

SELECT
    CASE
        WHEN order_count = 1 THEN 'One-time customer'
        ELSE 'Repeat customer'
    END AS customer_type,
    COUNT(*) AS total_customers
FROM (
    SELECT
        c.customer_unique_id,
        COUNT(o.order_id) AS order_count
    FROM orders o
    JOIN order_customers c
        ON o.customer_id = c.customer_id
    GROUP BY c.customer_unique_id
) AS customer_orders
GROUP BY customer_type;

SELECT
    ROUND(
        AVG(TIMESTAMPDIFF(
            DAY,
            order_purchase_timestamp,
            order_delivered_customer_date
        )), 2
    ) AS average_delivery_days,

    SUM(
        CASE
            WHEN order_delivered_customer_date > order_estimated_delivery_date
            THEN 1
            ELSE 0
        END
    ) AS late_orders,

    COUNT(*) AS total_delivered_orders

FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL;


SELECT
    c.customer_state,
    ROUND(SUM(oi.price), 2) AS total_revenue
FROM orders o
JOIN order_customers c
    ON o.customer_id = c.customer_id
JOIN orders_items oi
    ON o.order_id = oi.order_id
GROUP BY c.customer_state
ORDER BY total_revenue DESC;

WITH monthly_orders AS (
    SELECT
        DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS month,
        COUNT(order_id) AS total_orders
    FROM orders
    GROUP BY month
)

SELECT
    month,
    total_orders,
    LAG(total_orders) OVER (ORDER BY month) AS previous_month_orders,
    ROUND(
        (total_orders - LAG(total_orders) OVER (ORDER BY month))
        * 100.0 /
        NULLIF(LAG(total_orders) OVER (ORDER BY month), 0),
        2
    ) AS growth_percentage
FROM monthly_orders
ORDER BY month;


SELECT
    payment_type,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(payment_value), 2) AS total_revenue
FROM order_payments
GROUP BY payment_type
ORDER BY total_revenue DESC;

SELECT
    p.product_category_name,
    ROUND(SUM(oi.price), 2) AS total_revenue
FROM order_products p
JOIN orders_items oi
    ON p.product_id = oi.product_id
GROUP BY p.product_category_name
HAVING SUM(oi.price) > 1000000
ORDER BY total_revenue DESC;

SELECT
    order_status,
    COUNT(order_id) AS total_orders,
    ROUND(
        COUNT(order_id) * 100.0 /
        (SELECT COUNT(*) FROM orders),
        2
    ) AS percentage
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;

SELECT
    ROUND(
        SUM(payment_value) / COUNT(DISTINCT order_id),
        2
    ) AS average_order_value
FROM order_payments;

SELECT
    customer_state,
    COUNT(DISTINCT customer_unique_id) AS total_customers
FROM order_customers
GROUP BY customer_state
ORDER BY total_customers DESC
LIMIT 10;

SELECT
    product_category_name,
    total_revenue,
    RANK() OVER (ORDER BY total_revenue DESC) AS revenue_rank
FROM (
    SELECT
        p.product_category_name,
        ROUND(SUM(oi.price), 2) AS total_revenue
    FROM order_products p
    JOIN orders_items oi
        ON p.product_id = oi.product_id
    GROUP BY p.product_category_name
) AS category_sales
ORDER BY revenue_rank;


WITH monthly_revenue AS (
    SELECT
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
        SUM(p.payment_value) AS revenue
    FROM orders o
    JOIN order_payments p
        ON o.order_id = p.order_id
    GROUP BY month
)

SELECT
    month,
    ROUND(revenue, 2) AS monthly_revenue,
    ROUND(
        SUM(revenue) OVER (ORDER BY month),
        2
    ) AS cumulative_revenue
FROM monthly_revenue
ORDER BY month;

SELECT
    c.customer_state,
    COUNT(o.order_id) AS total_delivered,
    SUM(
        CASE
            WHEN o.order_delivered_customer_date >
                 o.order_estimated_delivery_date
            THEN 1
            ELSE 0
        END
    ) AS late_orders,
    ROUND(
        SUM(
            CASE
                WHEN o.order_delivered_customer_date >
                     o.order_estimated_delivery_date
                THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(o.order_id),
        2
    ) AS late_delivery_percentage
FROM orders o
JOIN order_customers c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL
GROUP BY c.customer_state
ORDER BY late_delivery_percentage DESC;


SELECT
    DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS month,
    COUNT(order_id) AS total_orders,
    SUM(
        CASE
            WHEN order_status = 'canceled' THEN 1
            ELSE 0
        END
    ) AS cancelled_orders,
    ROUND(
        SUM(
            CASE
                WHEN order_status = 'canceled' THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(order_id),
        2
    ) AS cancellation_percentage
FROM orders
GROUP BY month
ORDER BY month;

SELECT
    p.product_category_name,
    ROUND(AVG(oi.freight_value), 2) AS average_freight
FROM order_products p
JOIN orders_items oi
    ON p.product_id = oi.product_id
GROUP BY p.product_category_name
ORDER BY average_freight DESC
LIMIT 10;

SELECT
    ROUND(AVG(item_count), 2) AS average_items_per_order
FROM (
    SELECT
        order_id,
        COUNT(*) AS item_count
    FROM orders_items
    GROUP BY order_id
) AS order_summary;


SELECT
    payment_type,
    ROUND(AVG(payment_installments), 2) AS average_installments,
    COUNT(*) AS payment_records
FROM order_payments
GROUP BY payment_type
ORDER BY average_installments DESC;

 DESCRIBE orders;
DESCRIBE order_customers;
DESCRIBE orders_items;
DESCRIBE order_payments;
DESCRIBE order_products;


-- 1. TEXT can't be used directly as a key, so convert the IDs
ALTER TABLE order_customers MODIFY customer_id VARCHAR(50);
ALTER TABLE orders MODIFY order_id VARCHAR(50), MODIFY customer_id VARCHAR(50);
ALTER TABLE order_products MODIFY product_id VARCHAR(50);
ALTER TABLE orders_items MODIFY order_id VARCHAR(50), MODIFY product_id VARCHAR(50);
ALTER TABLE order_payments MODIFY order_id VARCHAR(50);

-- 2. Primary keys
ALTER TABLE order_customers ADD PRIMARY KEY (customer_id);
ALTER TABLE orders ADD PRIMARY KEY (order_id);
ALTER TABLE order_products ADD PRIMARY KEY (product_id);
ALTER TABLE orders_items ADD PRIMARY KEY (order_id, order_item_id);
ALTER TABLE order_payments ADD PRIMARY KEY (order_id, payment_sequential);

-- 3. Foreign keys (these draw the lines)
ALTER TABLE orders ADD FOREIGN KEY (customer_id) REFERENCES order_customers(customer_id);
ALTER TABLE orders_items ADD FOREIGN KEY (order_id) REFERENCES orders(order_id);
 -- 1. Add the missing product IDs
INSERT INTO order_products (product_id)
SELECT DISTINCT i.product_id
FROM orders_items i
LEFT JOIN order_products p ON i.product_id = p.product_id
WHERE p.product_id IS NULL;

-- 2. Retry the failed foreign key
ALTER TABLE orders_items ADD FOREIGN KEY (product_id) REFERENCES order_products(product_id);

-- 3. Payments (not shown as run yet)
ALTER TABLE order_payments ADD FOREIGN KEY (order_id) REFERENCES orders(order_id);
