from pathlib import Path

import numpy as np
import pandas as pd

REGIONS = ["Baden-Wuerttemberg", "Bavaria", "North Rhine-Westphalia", "Hesse", "Berlin"]
PRODUCTS = {"Sensor Kit": 120.0, "Controller": 340.0, "Gateway": 210.0, "Service Plan": 80.0}


def generate(out: Path, seed: int = 7, n_customers: int = 60, n_orders: int = 1500) -> None:
    rng = np.random.default_rng(seed)
    out.mkdir(parents=True, exist_ok=True)
    customers = pd.DataFrame({
        "customer_id": [f"C{i:03d}" for i in range(1, n_customers + 1)],
        "name": [f"Customer {i}" for i in range(1, n_customers + 1)],
        "region": rng.choice(REGIONS, n_customers),
    })
    dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n_orders), unit="D")
    prod = rng.choice(list(PRODUCTS), n_orders)
    orders = pd.DataFrame({
        "order_id": [f"O{i:05d}" for i in range(1, n_orders + 1)],
        "customer_id": rng.choice(customers["customer_id"], n_orders),
        "order_date": dates.strftime("%Y-%m-%d"),
        "product": prod,
        "quantity": rng.integers(1, 12, n_orders),
        "unit_price": [PRODUCTS[p] for p in prod],
    })
    # deliberate data problems
    orders.loc[rng.choice(n_orders, 15, replace=False), "quantity"] = -1
    orders.loc[rng.choice(n_orders, 10, replace=False), "customer_id"] = np.nan
    orders.loc[rng.choice(n_orders, 8, replace=False), "order_date"] = "31.02.2025"
    orders = pd.concat([orders, orders.sample(12, random_state=1)], ignore_index=True)  # duplicates
    orders.to_csv(out / "orders.csv", index=False)
    customers.to_csv(out / "customers.csv", index=False)
