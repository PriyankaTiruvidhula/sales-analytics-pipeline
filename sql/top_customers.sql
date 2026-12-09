SELECT c.customer_id, c.name, c.region, ROUND(SUM(o.revenue), 2) AS revenue
FROM orders o JOIN customers c USING (customer_id)
GROUP BY c.customer_id ORDER BY revenue DESC LIMIT 10;
