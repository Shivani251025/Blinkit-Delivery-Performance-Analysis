-- 1(a): Stores located in Mumbai

SELECT *
FROM dark_stores
WHERE city = 'Mumbai';

-- 1(b): Show unique clusters

SELECT DISTINCT cluster
FROM dark_stores;

-- 1(c): Stores whose names start with Powai

SELECT *
FROM dark_stores
WHERE store_name LIKE 'Powai%';

-- 1(d): Top 5 slowest delivered orders

SELECT order_id, delivery_minutes
FROM orders
WHERE status = 'Delivered'
ORDER BY delivery_minutes DESC, order_id ASC
LIMIT 5;

-- 1(e): Delivered orders taking 11 to 15 minutes

SELECT order_id, delivery_minutes
FROM orders
WHERE status = 'Delivered'
  AND delivery_minutes BETWEEN 11 AND 15;

  -- 1(f): Orders where delivery time is missing

SELECT order_id, status, delivery_minutes
FROM orders
WHERE delivery_minutes IS NULL;

-- 1(g): Calculate minutes over the 10-minute SLA
SELECT
    order_id,
    delivery_minutes,
    delivery_minutes - 10 AS minutes_over_sla
FROM orders
WHERE status = 'Delivered'
  AND delivery_minutes > 10;