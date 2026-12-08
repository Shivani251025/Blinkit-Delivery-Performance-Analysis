-- Q1: Delivery Bottleneck by City, Cluster and Hour Band
-- Include cells with at least 150 delivered orders

WITH segment_data AS (
    SELECT
        s.city,
        s.cluster,
        h.band AS hour_band,
        COUNT(*) AS delivered_orders,
        SUM(
            CASE
                WHEN o.delivery_minutes <= 10 THEN 1
                ELSE 0
            END
        ) AS orders_within_sla
    FROM orders o
    JOIN dark_stores s
        ON o.store_id = s.store_id
    JOIN hour_bands h
        ON STRFTIME('%H', o.order_ts) = h.hour_text
    WHERE o.status = 'Delivered'
    GROUP BY s.city, s.cluster, h.band
)

SELECT
    city,
    cluster,
    hour_band,
    delivered_orders,
    orders_within_sla,
    ROUND(
        100.0 * orders_within_sla / delivered_orders,
        2
    ) AS sla_compliance_pct
FROM segment_data
WHERE delivered_orders >= 150
ORDER BY sla_compliance_pct ASC;

-- Q2: Rank SLA Bottlenecks
-- Rank segments within each city and across all cities

WITH segment_data AS (
    SELECT
        s.city,
        s.cluster,
        h.band AS hour_band,
        COUNT(*) AS delivered_orders,
        SUM(
            CASE
                WHEN o.delivery_minutes <= 10 THEN 1
                ELSE 0
            END
        ) AS orders_within_sla
    FROM orders o
    JOIN dark_stores s
        ON o.store_id = s.store_id
    JOIN hour_bands h
        ON STRFTIME('%H', o.order_ts) = h.hour_text
    WHERE o.status = 'Delivered'
    GROUP BY s.city, s.cluster, h.band
),

ranked_segments AS (
    SELECT
        city,
        cluster,
        hour_band,
        delivered_orders,
        orders_within_sla,
        ROUND(
            100.0 * orders_within_sla / delivered_orders,
            2
        ) AS sla_compliance_pct,
        RANK() OVER (
            PARTITION BY city
            ORDER BY
                100.0 * orders_within_sla / delivered_orders ASC
        ) AS city_rank,
        RANK() OVER (
            ORDER BY
                100.0 * orders_within_sla / delivered_orders ASC
        ) AS overall_rank
    FROM segment_data
    WHERE delivered_orders >= 150
)

SELECT *
FROM ranked_segments
ORDER BY overall_rank ASC;