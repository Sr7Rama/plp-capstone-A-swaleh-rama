-- 1. Category revenue: join order items to product attributes.
SELECT
    COALESCE(p.product_category_name, 'unknown') AS product_category_name,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    ROUND(SUM(o.price), 2) AS product_revenue_brl,
    ROUND(SUM(o.item_total_value), 2) AS gmv_brl
FROM orders_fact AS o
LEFT JOIN products_dim AS p ON p.product_id = o.product_id
GROUP BY COALESCE(p.product_category_name, 'unknown')
HAVING COUNT(DISTINCT o.order_id) >= 100
ORDER BY gmv_brl DESC
LIMIT 10;

-- 2. State-level delivery performance: group and filter for meaningful volume.
SELECT
    customer_state,
    COUNT(DISTINCT order_id) AS delivered_orders,
    ROUND(SUM(item_total_value), 2) AS gmv_brl,
    ROUND(AVG(delivery_days), 2) AS avg_delivery_days,
    ROUND(100.0 * AVG(is_late), 2) AS late_delivery_pct
FROM orders_fact
GROUP BY customer_state
HAVING COUNT(DISTINCT order_id) >= 1000
ORDER BY gmv_brl DESC;

-- 3. Complete monthly series; suppress growth rates on a tiny prior-month base.
WITH RECURSIVE months(month_start) AS (
    SELECT date(MIN(order_purchase_timestamp), 'start of month')
    FROM orders_fact
    UNION ALL
    SELECT date(month_start, '+1 month')
    FROM months
    WHERE month_start < (
        SELECT date(MAX(order_purchase_timestamp), 'start of month')
        FROM orders_fact
    )
),
monthly AS (
    SELECT
        strftime('%Y-%m', months.month_start) AS order_month,
        COUNT(DISTINCT orders_fact.order_id) AS delivered_orders,
        COALESCE(SUM(orders_fact.item_total_value), 0) AS gmv_brl
    FROM months
    LEFT JOIN orders_fact
      ON strftime('%Y-%m', orders_fact.order_purchase_timestamp)
         = strftime('%Y-%m', months.month_start)
    GROUP BY months.month_start
),
monthly_with_prior AS (
    SELECT
        order_month,
        delivered_orders,
        gmv_brl,
        LAG(gmv_brl) OVER (ORDER BY order_month) AS prior_month_gmv_brl
    FROM monthly
)
SELECT
    order_month,
    delivered_orders,
    ROUND(gmv_brl, 2) AS gmv_brl,
    ROUND(prior_month_gmv_brl, 2) AS prior_month_gmv_brl,
    CASE
        WHEN prior_month_gmv_brl >= 10000
        THEN ROUND(
            100.0 * (gmv_brl - prior_month_gmv_brl) / prior_month_gmv_brl,
            2
        )
    END AS mom_growth_pct
FROM monthly_with_prior
ORDER BY order_month;

-- 4. Rank top categories within high-volume states.
WITH state_category AS (
    SELECT
        o.customer_state,
        p.product_category_name,
        SUM(o.item_total_value) AS gmv_brl,
        RANK() OVER (
            PARTITION BY o.customer_state
            ORDER BY SUM(o.item_total_value) DESC
        ) AS category_rank
    FROM orders_fact AS o
    LEFT JOIN products_dim AS p ON p.product_id = o.product_id
    WHERE o.customer_state IN ('SP', 'RJ', 'MG')
    GROUP BY o.customer_state, p.product_category_name
)
SELECT customer_state, product_category_name, ROUND(gmv_brl, 2) AS gmv_brl
FROM state_category
WHERE category_rank <= 3
ORDER BY customer_state, category_rank;

-- 5. Payment method values, using payment-level records rather than item joins.
SELECT
    payment_type,
    COUNT(DISTINCT order_id) AS orders_with_method,
    ROUND(SUM(payment_value), 2) AS payment_value_brl,
    ROUND(AVG(payment_value), 2) AS avg_payment_record_brl,
    ROUND(AVG(payment_installments), 2) AS avg_installments
FROM payments_fact
GROUP BY payment_type
HAVING COUNT(DISTINCT order_id) >= 1000
ORDER BY payment_value_brl DESC;

-- 6. Compare order-value bands with delivery performance at order grain.
WITH order_totals AS (
    SELECT
        order_id,
        customer_state,
        SUM(item_total_value) AS order_gmv_brl,
        AVG(delivery_days) AS delivery_days,
        MAX(is_late) AS is_late
    FROM orders_fact
    GROUP BY order_id, customer_state
)
SELECT
    customer_state,
    CASE
        WHEN order_gmv_brl < 100 THEN 'Under BRL 100'
        WHEN order_gmv_brl < 250 THEN 'BRL 100-249.99'
        ELSE 'BRL 250+'
    END AS order_value_band,
    COUNT(*) AS orders,
    ROUND(AVG(order_gmv_brl), 2) AS avg_order_gmv_brl,
    ROUND(AVG(delivery_days), 2) AS avg_delivery_days,
    ROUND(100.0 * AVG(is_late), 2) AS late_delivery_pct
FROM order_totals
GROUP BY customer_state, order_value_band
HAVING COUNT(*) >= 10
ORDER BY customer_state, avg_order_gmv_brl DESC;

