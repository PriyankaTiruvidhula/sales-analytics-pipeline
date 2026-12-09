from pathlib import Path

from .generate_data import generate
from .pipeline import load
from .report import build_report

ROOT = Path(__file__).resolve().parents[2]


def main():
    data = ROOT / "data"
    generate(data)
    stats = load(data, data / "sales.db")
    print("load stats:", stats)
    build_report(data / "sales.db", ROOT / "reports", stats)
    print("report written to", ROOT / "reports")


if __name__ == "__main__":
    main()
