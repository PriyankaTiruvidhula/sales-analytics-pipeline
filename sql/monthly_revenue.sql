SELECT substr(order_date, 1, 7) AS month, ROUND(SUM(revenue), 2) AS revenue, COUNT(*) AS orders
FROM orders GROUP BY month ORDER BY month;
