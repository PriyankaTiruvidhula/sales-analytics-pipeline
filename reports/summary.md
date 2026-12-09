# Sales summary (synthetic data)

- Rows read: 1512, loaded: 1467, rejected: 45
- Rejection reasons: {'non-positive quantity': 15, 'duplicate order_id': 12, 'missing customer_id': 10, 'invalid order_date': 8}
- Total revenue: 1,666,060.00 EUR
- Best month: 2025-10 (160,210.00 EUR)
- Top region: Berlin (28.9% of revenue)

## Top 5 customers

| customer_id   | name        | region             |   revenue |
|:--------------|:------------|:-------------------|----------:|
| C022          | Customer 22 | Bavaria            |     45230 |
| C051          | Customer 51 | Baden-Wuerttemberg |     43020 |
| C042          | Customer 42 | Bavaria            |     40700 |
| C016          | Customer 16 | Berlin             |     39500 |
| C045          | Customer 45 | Berlin             |     39310 |

## Month-over-month growth

  month  revenue  mom_growth_pct
2025-01 137440.0             NaN
2025-02 126280.0            -8.1
2025-03 155540.0            23.2
2025-04 151300.0            -2.7
2025-05 115110.0           -23.9
2025-06 154010.0            33.8
2025-07 141330.0            -8.2
2025-08 123040.0           -12.9
2025-09 124110.0             0.9
2025-10 160210.0            29.1
2025-11 137100.0           -14.4
2025-12 140590.0             2.5

![regions](region_revenue.png)
