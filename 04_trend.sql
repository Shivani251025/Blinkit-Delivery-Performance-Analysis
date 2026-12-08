-- Q1: Daily SLA Compliance Trend

SELECT
    DATE(o.order_ts) AS order_date,
    COUNT(*) AS delivered_orders,
    SUM(
        CASE
            WHEN o.delivery_minutes <= 10 THEN 1
            ELSE 0
        END
    ) AS orders_within_sla,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN o.delivery_minutes <= 10 THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS sla_compliance_pct
FROM orders o
WHERE o.status = 'Delivered'
GROUP BY DATE(o.order_ts)
ORDER BY order_date;

-- Q2: Compare First 7 Days vs Last 7 Days

SELECT
    CASE
        WHEN DATE(order_ts) BETWEEN '2026-10-05' AND '2026-10-11'
            THEN 'First 7 Days'
        WHEN DATE(order_ts) BETWEEN '2026-10-26' AND '2026-11-01'
            THEN 'Last 7 Days'
    END AS period,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END)
        AS orders_within_sla,
    ROUND(
        100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS sla_compliance_pct
FROM orders
WHERE status = 'Delivered'
  AND (
      DATE(order_ts) BETWEEN '2026-10-05' AND '2026-10-11'
      OR DATE(order_ts) BETWEEN '2026-10-26' AND '2026-11-01'
  )
GROUP BY period
ORDER BY period;