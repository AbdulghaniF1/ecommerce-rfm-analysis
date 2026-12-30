-- 1) ملخص المبيعات والطلبات المكتملة حسب الفئة
SELECT
    p.category,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.status = 'Completed'
GROUP BY p.category
ORDER BY revenue DESC;

-- 2) المبيعات حسب المدينة
SELECT
    c.city,
    COUNT(DISTINCT o.order_id) AS completed_orders,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.status = 'Completed'
GROUP BY c.city
ORDER BY revenue DESC;

-- 3) نسبة حالة الطلبات (مكتمل / ملغي / مرتجع)
SELECT
    status,
    COUNT(*) AS orders_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM orders), 2) AS pct_of_total
FROM orders
GROUP BY status
ORDER BY orders_count DESC;

-- 4) حساب RFM لكل عميل (Recency, Frequency, Monetary)
WITH customer_metrics AS (
    SELECT
        c.customer_id,
        c.segment,
        c.city,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(oi.quantity * oi.unit_price), 2) AS monetary,
        MAX(o.order_date) AS last_order_date,
        CAST(julianday('2026-12-01') - julianday(MAX(o.order_date)) AS INTEGER) AS recency_days
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'Completed'
    GROUP BY c.customer_id, c.segment, c.city
)
SELECT *
FROM customer_metrics
ORDER BY monetary DESC;
