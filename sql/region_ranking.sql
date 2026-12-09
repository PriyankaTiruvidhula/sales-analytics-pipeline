SELECT region, ROUND(revenue, 2) AS revenue, RANK() OVER (ORDER BY revenue DESC) AS rnk,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 1) AS share_pct
FROM (SELECT c.region, SUM(o.revenue) AS revenue FROM orders o JOIN customers c USING (customer_id) GROUP BY c.region);
