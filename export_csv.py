import sqlite3
import pandas as pd

conn = sqlite3.connect("blinkit_sla.db")

query = """
SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'Delivered' THEN 1 ELSE 0 END)
        AS delivered_orders,
    SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END)
        AS cancelled_orders,
    SUM(CASE
        WHEN status = 'Delivered' AND delivery_minutes <= 10
        THEN 1 ELSE 0
    END) AS within_sla_orders,
    ROUND(
        100.0 * SUM(CASE
            WHEN status = 'Delivered' AND delivery_minutes <= 10
            THEN 1 ELSE 0
        END) /
        SUM(CASE WHEN status = 'Delivered' THEN 1 ELSE 0 END),
        2
    ) AS sla_compliance_pct
FROM orders;
"""

df = pd.read_sql_query(query, conn)

df.to_csv("kpi_summary.csv", index=False)

print(df)
print("kpi_summary.csv exported successfully!")

# Export Daily Compliance

query = """
SELECT
    DATE(order_ts) AS order_date,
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
GROUP BY DATE(order_ts)
ORDER BY order_date;
"""

df = pd.read_sql_query(query, conn)
df.to_csv("daily_compliance.csv", index=False)

print("Daily compliance rows:", len(df))
print("daily_compliance.csv exported successfully!")

# Export Category Compliance


# Export Category Compliance

query = """
SELECT
    category,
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
GROUP BY category
ORDER BY sla_compliance_pct ASC;
"""


df = pd.read_sql_query(query, conn)
df.to_csv("category_compliance.csv", index=False)

print("Category rows:", len(df))
print("category_compliance.csv exported successfully!")

# Export Cluster Band Cells

query = """
SELECT
    s.city,
    s.cluster,
    h.band AS hour_band,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN o.delivery_minutes <= 10 THEN 1 ELSE 0 END)
        AS orders_within_sla,
    ROUND(
        100.0 * SUM(CASE WHEN o.delivery_minutes <= 10 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS sla_compliance_pct
FROM orders o
JOIN dark_stores s
    ON o.store_id = s.store_id
JOIN hour_bands h
    ON STRFTIME('%H', o.order_ts) = h.hour_text
WHERE o.status = 'Delivered'
GROUP BY s.city, s.cluster, h.band
HAVING COUNT(*) >= 150
ORDER BY sla_compliance_pct ASC;
"""

df = pd.read_sql_query(query, conn)
df.to_csv("cluster_band_cells.csv", index=False)

print("Cluster band rows:", len(df))
print("cluster_band_cells.csv exported successfully!")


query = """
WITH cell_stats AS (
    SELECT
        ds.city,
        ds.cluster,
        h.band,
        COUNT(*) AS delivered_orders,
        SUM(o.within_sla) AS within_sla_orders,
        ROUND(
            SUM(o.within_sla) * 100.0 / COUNT(o.delivery_minutes), 2
        ) AS compliance_pct
    FROM orders o
    JOIN dark_stores ds
        ON o.store_id = ds.store_id
    JOIN hour_bands h
        ON STRFTIME('%H', o.order_ts) = h.hour_text
    WHERE o.status = 'Delivered'
    GROUP BY ds.city, ds.cluster, h.band
),
ranked AS (
    SELECT *,
        RANK() OVER (
            PARTITION BY city ORDER BY compliance_pct ASC
        ) AS rank_in_city,
        RANK() OVER (
            ORDER BY compliance_pct ASC
        ) AS rank_overall
    FROM cell_stats
),
focus_cells AS (
    SELECT *
    FROM ranked
    WHERE rank_in_city = 1
       OR rank_overall = (SELECT MAX(rank_overall) FROM ranked)
)
SELECT
    o.order_id,
    ds.city,
    ds.cluster,
    h.band,
    o.delivery_minutes
FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN hour_bands h
    ON STRFTIME('%H', o.order_ts) = h.hour_text
JOIN focus_cells f
    ON ds.city = f.city
    AND ds.cluster = f.cluster
    AND h.band = f.band
WHERE o.status = 'Delivered'
ORDER BY ds.cluster, h.band, o.order_id;
"""

df = pd.read_sql_query(query, conn)
df.to_csv("focus_delivery_minutes.csv", index=False)

print("Focus delivery rows:", len(df))
print("focus_delivery_minutes.csv exported successfully!")

conn.close()