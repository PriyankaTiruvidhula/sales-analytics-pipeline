import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


def query(con, name: str) -> pd.DataFrame:
    return pd.read_sql_query((SQL_DIR / f"{name}.sql").read_text(), con)


def build_report(db_path: Path, out_dir: Path, load_stats: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path)
    monthly, mom = query(con, "monthly_revenue"), query(con, "mom_growth")
    top, regions = query(con, "top_customers"), query(con, "region_ranking")
    con.close()

    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.bar(monthly["month"], monthly["revenue"], color="#1f3864")
    ax.set_title("Monthly revenue (synthetic data)")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(out_dir / "monthly_revenue.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.barh(regions["region"], regions["revenue"], color="#2e75b6")
    ax.set_title("Revenue by region (synthetic data)")
    fig.tight_layout()
    fig.savefig(out_dir / "region_revenue.png", dpi=120)
    plt.close(fig)

    best = monthly.loc[monthly["revenue"].idxmax()]
    lines = [
        "# Sales summary (synthetic data)", "",
        f"- Rows read: {load_stats['read']}, loaded: {load_stats['loaded']}, rejected: {load_stats['rejected']}",
        f"- Rejection reasons: {load_stats['reasons']}",
        f"- Total revenue: {monthly['revenue'].sum():,.2f} EUR",
        f"- Best month: {best['month']} ({best['revenue']:,.2f} EUR)",
        f"- Top region: {regions.iloc[0]['region']} ({regions.iloc[0]['share_pct']}% of revenue)",
        "", "## Top 5 customers", "", top.head(5).to_markdown(index=False) if _has_tabulate() else top.head(5).to_string(index=False),
        "", "## Month-over-month growth", "", mom.to_string(index=False),
        "", "![monthly](monthly_revenue.png)", "![regions](region_revenue.png)",
    ]
    (out_dir / "summary.md").write_text("\n".join(lines))


def _has_tabulate() -> bool:
    try:
        import tabulate  # noqa: F401
        return True
    except ImportError:
        return False
