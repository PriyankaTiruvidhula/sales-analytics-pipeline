import sqlite3
from pathlib import Path

import pandas as pd


def clean_orders(orders: pd.DataFrame, customers: pd.DataFrame):
    """Return (clean, rejected). Every rejected row carries a reason."""
    df = orders.copy()
    df["reject_reason"] = None

    def flag(mask, reason):
        df.loc[mask & df["reject_reason"].isna(), "reject_reason"] = reason

    flag(df.duplicated(subset="order_id", keep="first"), "duplicate order_id")
    flag(df["customer_id"].isna(), "missing customer_id")
    flag(~df["customer_id"].isin(customers["customer_id"]) & df["customer_id"].notna(), "unknown customer_id")
    parsed = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    flag(parsed.isna(), "invalid order_date")
    flag(~(df["quantity"] > 0), "non-positive quantity")
    flag(~(df["unit_price"] > 0), "non-positive unit_price")
    df["order_date"] = parsed.dt.strftime("%Y-%m-%d")
    rejected = df[df["reject_reason"].notna()]
    clean = df[df["reject_reason"].isna()].drop(columns="reject_reason").copy()
    clean["revenue"] = clean["quantity"] * clean["unit_price"]
    return clean, rejected


SCHEMA = """
DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS customers;
CREATE TABLE customers (customer_id TEXT PRIMARY KEY, name TEXT NOT NULL, region TEXT NOT NULL);
CREATE TABLE orders (
  order_id TEXT PRIMARY KEY,
  customer_id TEXT NOT NULL REFERENCES customers(customer_id),
  order_date TEXT NOT NULL, product TEXT NOT NULL,
  quantity INTEGER NOT NULL CHECK (quantity > 0),
  unit_price REAL NOT NULL CHECK (unit_price > 0),
  revenue REAL NOT NULL);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_customer ON orders(customer_id);
"""


def load(data_dir: Path, db_path: Path) -> dict:
    orders = pd.read_csv(data_dir / "orders.csv")
    customers = pd.read_csv(data_dir / "customers.csv")
    clean, rejected = clean_orders(orders, customers)
    rejected.to_csv(data_dir / "rejected_orders.csv", index=False)
    con = sqlite3.connect(db_path)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA)
    customers.to_sql("customers", con, if_exists="append", index=False)
    clean.to_sql("orders", con, if_exists="append", index=False)
    con.commit()
    con.close()
    return {"read": len(orders), "loaded": len(clean), "rejected": len(rejected),
            "reasons": rejected["reject_reason"].value_counts().to_dict()}
