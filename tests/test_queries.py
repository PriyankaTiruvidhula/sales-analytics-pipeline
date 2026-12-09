import sqlite3
from pathlib import Path

import pandas as pd

from salespipe.pipeline import SCHEMA
from salespipe.report import query


def tiny_db():
    con = sqlite3.connect(":memory:")
    con.executescript(SCHEMA)
    con.executemany("INSERT INTO customers VALUES (?,?,?)",
                    [("C1", "A", "Bavaria"), ("C2", "B", "Hesse")])
    con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?)", [
        ("O1", "C1", "2025-01-10", "X", 1, 100.0, 100.0),
        ("O2", "C1", "2025-02-10", "X", 3, 100.0, 300.0),
        ("O3", "C2", "2025-02-11", "X", 1, 50.0, 50.0)])
    return con


def test_monthly_revenue():
    df = query(tiny_db(), "monthly_revenue")
    assert df["revenue"].tolist() == [100.0, 350.0] and df["orders"].tolist() == [1, 2]


def test_mom_growth():
    df = query(tiny_db(), "mom_growth")
    assert pd.isna(df.loc[0, "mom_growth_pct"]) and df.loc[1, "mom_growth_pct"] == 250.0


def test_top_customers_order():
    df = query(tiny_db(), "top_customers")
    assert df["customer_id"].tolist() == ["C1", "C2"]


def test_region_ranking_shares():
    df = query(tiny_db(), "region_ranking")
    assert df.loc[0, "region"] == "Bavaria" and df["share_pct"].sum() == 100.0
