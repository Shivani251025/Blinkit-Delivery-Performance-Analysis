import sqlite3

conn = sqlite3.connect("blinkit_sla.db")

query = """
SELECT
    COUNT(*) AS delivered_orders,
    SUM(within_sla) AS orders_within_10_min,
    ROUND(
        100.0 * SUM(within_sla) / COUNT(*),
        2
    ) AS sla_compliance_pct
FROM orders
WHERE status = 'Delivered';
"""

result = conn.execute(query).fetchone()

print("Delivered orders:", result[0])
print("Within 10 minutes:", result[1])
print("SLA compliance (%):", result[2])


print("\n--- TEST 1: Mumbai Stores ---")

query2 = """
SELECT *
FROM dark_stores
WHERE city = 'Mumbai';
"""

results = conn.execute(query2).fetchall()

for row in results:
    print(row)

print("Total Mumbai stores:", len(results))

print("\n--- TEST 2: Unique Clusters ---")

query3 = """
SELECT DISTINCT cluster
FROM dark_stores;
"""

results = conn.execute(query3).fetchall()

for row in results:
    print(row)

print("Total unique clusters:", len(results))

print("\n--- TEST 3: Powai Stores ---")

query4 = """
SELECT *
FROM dark_stores
WHERE store_name LIKE 'Powai%';
"""

results = conn.execute(query4).fetchall()

for row in results:
    print(row)

print("Total Powai stores:", len(results))

print("\n--- TEST 4: Top 5 Slowest Orders ---")

query5 = """
SELECT order_id, delivery_minutes
FROM orders
WHERE status = 'Delivered'
ORDER BY delivery_minutes DESC, order_id ASC
LIMIT 5;
"""

results = conn.execute(query5).fetchall()

for row in results:
    print(row)

print("\n--- TEST 5: Orders Between 11 and 15 Minutes ---")

query6 = """
SELECT order_id, delivery_minutes
FROM orders
WHERE status = 'Delivered'
  AND delivery_minutes BETWEEN 11 AND 15;
"""

results = conn.execute(query6).fetchall()

print("Total orders:", len(results))
print("First 10 results:")

for row in results[:10]:
    print(row)

print("\n--- TEST 6: Missing Delivery Time ---")

query7 = """
SELECT order_id, status, delivery_minutes
FROM orders
WHERE delivery_minutes IS NULL;
"""

results = conn.execute(query7).fetchall()

print("Total orders with missing delivery time:", len(results))

for row in results[:10]:
    print(row)


print("\n--- TEST 7: Minutes Over SLA ---")

query8 = """
SELECT
    order_id,
    delivery_minutes,
    delivery_minutes - 10 AS minutes_over_sla
FROM orders
WHERE status = 'Delivered';
"""

results = conn.execute(query8).fetchall()

print("Total delivered orders:", len(results))
print("First 10 results:")

for row in results[:10]:
    print(row)

print("\n--- TEST 8: Overall SLA Compliance ---")

query9 = """
SELECT
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END)
        AS orders_within_sla,
    ROUND(
        100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS sla_compliance_pct
FROM orders
WHERE status = 'Delivered';
"""

result = conn.execute(query9).fetchone()

print("Delivered orders:", result[0])
print("Within SLA:", result[1])
print("SLA compliance:", result[2], "%")

print("\n--- TEST 9: SLA by City and Cluster ---")

query10 = """
SELECT
    d.city,
    d.cluster,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN o.delivery_minutes <= 10 THEN 1 ELSE 0 END)
        AS orders_within_sla,
    ROUND(
        100.0 * SUM(CASE WHEN o.delivery_minutes <= 10 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS sla_compliance_pct
FROM orders o
JOIN dark_stores d
    ON o.store_id = d.store_id
WHERE o.status = 'Delivered'
GROUP BY d.city, d.cluster
ORDER BY sla_compliance_pct ASC;
"""

results = conn.execute(query10).fetchall()

for row in results:
    print(row)

print("Total city-cluster groups:", len(results))

print("\n--- TEST 10: SLA by Hour Band ---")

query11 = """
SELECT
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
JOIN hour_bands h
    ON STRFTIME('%H', o.order_ts) = h.hour_text
WHERE o.status = 'Delivered'
GROUP BY h.band
ORDER BY sla_compliance_pct ASC;
"""
results = conn.execute(query11).fetchall()

for row in results:
    print(row)

print("Total hour bands:", len(results))

print("\n--- CHECK: hour_bands table columns ---")

columns = conn.execute("PRAGMA table_info(hour_bands)").fetchall()

for column in columns:
    print(column)

#Test 11: Category-wise SLA

print("\n --- TEST 11: Category-wise SLA ---")

query12= """
SELECT
    o.category,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN o.delivery_minutes <= 10 THEN 1 ELSE 0 END)
        AS orders_within_sla,
    ROUND(
        100.0 * SUM(CASE WHEN o.delivery_minutes <= 10 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS sla_compliance_pct
FROM orders o
WHERE o.status = 'Delivered'
GROUP BY o.category
HAVING COUNT(*) > 1000
ORDER BY sla_compliance_pct ASC;
"""

results = conn.execute(query12).fetchall()

for row in results:
    print(row)

print("Total Categories:", len(results))

#TEST 12: Store-wise order count

print("\n --- TEST 12: Store-wise Order Count ---")

query  =  """
SELECT
      s.store_name,
      COUNT(o.order_id) AS total_orders
    FROM dark_stores s
    LEFT JOIN orders o
      ON s.store_id = o.store_id
    GROUP BY s.store_id, s.store_name
    ORDER BY total_orders ASC;
"""

results = conn.execute(query).fetchall()

for row in results:
    print(row)

# TEST 13: Delivery Bottleneck by City, Cluster and Hour Band

print("\n--- TEST 13: Delivery Bottleneck Segments ---")

query = """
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
"""

results = conn.execute(query).fetchall()

for row in results:
    print(row)

print("Total segments:", len(results))

# TEST 14: Rank SLA Bottlenecks

print("\n--- TEST 14: Rank SLA Bottlenecks ---")

query = """
WITH segment_data AS (
    SELECT
        s.city,
        s.cluster,
        h.band AS hour_band,
        COUNT(*) AS delivered_orders,
        SUM(CASE WHEN o.delivery_minutes <= 10 THEN 1 ELSE 0 END)
            AS orders_within_sla
    FROM orders o
    JOIN dark_stores s ON o.store_id = s.store_id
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
        ROUND(100.0 * orders_within_sla / delivered_orders, 2)
            AS sla_compliance_pct,
        RANK() OVER (
            PARTITION BY city
            ORDER BY 100.0 * orders_within_sla / delivered_orders
        ) AS city_rank,
        RANK() OVER (
            ORDER BY 100.0 * orders_within_sla / delivered_orders
        ) AS overall_rank
    FROM segment_data
    WHERE delivered_orders >= 150
)
SELECT *
FROM ranked_segments
ORDER BY overall_rank ASC;
"""

results = conn.execute(query).fetchall()

for row in results:
    print(row)

print("Total ranked segments:", len(results))

# TEST 15: Daily SLA Trend

print("\n--- TEST 15: Daily SLA Trend ---")

query = """
SELECT
    DATE(o.order_ts) AS order_date,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN o.delivery_minutes <= 10 THEN 1 ELSE 0 END)
        AS orders_within_sla,
    ROUND(
        100.0 * SUM(CASE WHEN o.delivery_minutes <= 10 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS sla_compliance_pct
FROM orders o
WHERE o.status = 'Delivered'
GROUP BY DATE(o.order_ts)
ORDER BY order_date;
"""

results = conn.execute(query).fetchall()

for row in results:
    print(row)

print("Total days:", len(results))

# TEST 16: First 7 Days vs Last 7 Days

print("\n--- TEST 16: First 7 Days vs Last 7 Days ---")

query = """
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
"""

results = conn.execute(query).fetchall()

for row in results:
    print(row)

conn.close()
