-- ====================================================================
-- EJERCICIO 3: Ticket medio por pedido de cada país
-- ====================================================================
SELECT
    c.country,
    COUNT(DISTINCT c.customer_key) AS total_customers,
    COUNT(DISTINCT f.order_number) AS total_orders,
    SUM(f.sales_amount)            AS total_sales,
    CAST(
        1.0 * SUM(f.sales_amount) / NULLIF(COUNT(DISTINCT f.order_number), 0)
        AS DECIMAL(10, 2)
    )                              AS avg_order_ticket
FROM gold.fact_sales f
JOIN gold.dim_customers c
    ON f.customer_key = c.customer_key
GROUP BY c.country
ORDER BY avg_order_ticket DESC;

-- si se confirma que australia tiene un ticket medio mayot