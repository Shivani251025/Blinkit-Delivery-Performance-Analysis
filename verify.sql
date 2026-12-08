-- Database verification

SELECT COUNT(*) AS dark_stores_count
FROM dark_stores;
-- Expected: 13

SELECT COUNT(*) AS hour_bands_count
FROM hour_bands;
-- Expected: 17

SELECT COUNT(*) AS orders_count
FROM orders;
-- Expected: 6000

SELECT status, COUNT(*) AS order_count
FROM orders
GROUP BY status;
-- Expected: Delivered = 5616, Cancelled = 384