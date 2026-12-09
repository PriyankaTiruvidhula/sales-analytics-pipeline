WITH m AS (
  SELECT substr(order_date, 1, 7) AS month, SUM(revenue) AS revenue FROM orders GROUP BY month)
SELECT month, ROUND(revenue, 2) AS revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) / LAG(revenue) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM m ORDER BY month;
