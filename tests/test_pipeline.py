import sqlite3
import pandas as pd
import pytest

from salespipe.generate_data import generate
from salespipe.pipeline import clean_orders, load
from salespipe.report import build_report

CUST = pd.DataFrame({"customer_id": ["C1", "C2"], "name": ["A", "B"], "region": ["Bavaria", "Hesse"]})


def orders(rows):
    return pd.DataFrame(rows, columns=["order_id", "customer_id", "order_date", "product", "quantity", "unit_price"])


def test_clean_accepts_valid_row():
    clean, rej = clean_orders(orders([["O1", "C1", "2025-01-05", "X", 2, 10.0]]), CUST)
    assert len(clean) == 1 and rej.empty and clean.iloc[0]["revenue"] == 20.0


@pytest.mark.parametrize("row,reason", [
    (["O1", None, "2025-01-05", "X", 1, 1.0], "missing customer_id"),
    (["O1", "C9", "2025-01-05", "X", 1, 1.0], "unknown customer_id"),
    (["O1", "C1", "31.02.2025", "X", 1, 1.0], "invalid order_date"),
    (["O1", "C1", "2025-02-30", "X", 1, 1.0], "invalid order_date"),
    (["O1", "C1", "2025-01-05", "X", -1, 1.0], "non-positive quantity"),
    (["O1", "C1", "2025-01-05", "X", 1, 0.0], "non-positive unit_price"),
])
def test_rejections(row, reason):
    clean, rej = clean_orders(orders([row]), CUST)
    assert clean.empty and rej.iloc[0]["reject_reason"] == reason


def test_duplicate_order_id_keeps_first():
    r = ["O1", "C1", "2025-01-05", "X", 1, 1.0]
    clean, rej = clean_orders(orders([r, r]), CUST)
    assert len(clean) == 1 and rej.iloc[0]["reject_reason"] == "duplicate order_id"


@pytest.fixture(scope="module")
def db(tmp_path_factory):
    d = tmp_path_factory.mktemp("data")
    generate(d)
    stats = load(d, d / "sales.db")
    return d, stats


def test_load_counts_add_up(db):
    d, s = db
    assert s["loaded"] + s["rejected"] == s["read"]
    assert s["rejected"] > 0 and "duplicate order_id" in s["reasons"]
    con = sqlite3.connect(d / "sales.db")
    assert con.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == s["loaded"]


def test_foreign_keys_and_no_bad_rows_in_db(db):
    d, _ = db
    con = sqlite3.connect(d / "sales.db")
    assert con.execute("SELECT COUNT(*) FROM orders o LEFT JOIN customers c USING(customer_id) WHERE c.customer_id IS NULL").fetchone()[0] == 0
    assert con.execute("SELECT COUNT(*) FROM orders WHERE quantity <= 0").fetchone()[0] == 0


def test_revenue_matches_pandas(db):
    d, _ = db
    con = sqlite3.connect(d / "sales.db")
    sql_total = con.execute("SELECT SUM(revenue) FROM orders").fetchone()[0]
    df = pd.read_sql_query("SELECT quantity, unit_price FROM orders", con)
    assert sql_total == pytest.approx((df.quantity * df.unit_price).sum())


def test_report_files(db, tmp_path):
    d, s = db
    build_report(d / "sales.db", tmp_path, s)
    assert (tmp_path / "summary.md").exists() and (tmp_path / "monthly_revenue.png").stat().st_size > 1000
