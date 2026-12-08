SELECT
    COUNT(*) AS total_orders
FROM orders;
SELECT
    COUNT(*) AS delivered_orders,
    SUM(within_sla) AS orders_within_10_min,
    ROUND(
        100.0 * SUM(within_sla) / COUNT(*),
        2
    ) AS sla_compliance_pct
FROM orders
WHERE status = 'Delivered';
