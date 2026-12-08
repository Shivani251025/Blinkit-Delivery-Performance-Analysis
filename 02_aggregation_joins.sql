-- 2(a): Overall SLA compliance
-- On-time means delivery_minutes <= 10

SELECT
    COUNT(*) AS delivered_orders,
    SUM(
        CASE
            WHEN delivery_minutes <= 10 THEN 1
            ELSE 0
        END
    ) AS orders_within_sla,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivery_minutes <= 10 THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS sla_compliance_pct
FROM orders
WHERE status = 'Delivered';

-- 2(b): SLA compliance by city and cluster

SELECT
    d.city,
    d.cluster,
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
JOIN dark_stores d
    ON o.store_id = d.store_id
WHERE o.status = 'Delivered'
GROUP BY d.city, d.cluster
ORDER BY sla_compliance_pct ASC;

-- 2(c): SLA compliance by hour band

SELECT
    h.band,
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
JOIN hour_bands h
    ON STRFTIME('%H', o.order_ts) = h.hour_text
WHERE o.status = 'Delivered'
GROUP BY h.band
ORDER BY sla_compliance_pct ASC;

-- Q4: Category-wise SLA
-- Show categories with more than 1000 delivered orders

SELECT
    o.category,
    COUNT(*) AS delivered_orders,
    SUM(
        CASE WHEN o.delivery_minutes <= 10 THEN 1 ELSE 0 END
    ) AS orders_within_sla,
    ROUND(
        100.0 * SUM(
            CASE WHEN o.delivery_minutes <= 10 THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS sla_compliance_pct
FROM orders o
WHERE o.status = 'Delivered'
GROUP BY o.category
HAVING COUNT(*) > 1000
ORDER BY sla_compliance_pct ASC;

-- Q5: Store-wise order Count
-- Inclued stores with zero orders

SELECT
     s.store_name,
     count(o.order_id) AS total_orders
FROM dark_stores s
LEFT JOIN orders o
    ON s.store_id = o.store_id
GROUP BY s.store_id, s.store_name
ORDER BY total_orders ASC;         
