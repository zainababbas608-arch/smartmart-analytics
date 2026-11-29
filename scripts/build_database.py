"""Build the SQLite database from cleaned CSV files."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
SCHEMA = ROOT / "sql" / "schema.sql"
DB = ROOT / "data" / "smartmart.db"

TABLES = ("customers", "products", "sales")  # dimension tables first: FK order


def load_csv(name: str) -> pd.DataFrame:
    path = CLEAN / f"{name}.csv"
    if not path.exists():
        raise SystemExit(f"Missing {path} — run notebooks/smartmart_data_prep.ipynb first")
    return pd.read_csv(path, dtype={"Customer_ID": str, "Product_ID": str})


def main() -> None:
    frames = {name: load_csv(name) for name in TABLES}

    if DB.exists():
        DB.unlink()

    conn = sqlite3.connect(DB)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        for name, frame in frames.items():
            frame.to_sql(name, conn, if_exists="append", index=False)
        conn.commit()

        counts = {
            table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in TABLES
        }
        revenue, profit = conn.execute(
            "SELECT ROUND(SUM(Line_Revenue), 2), ROUND(SUM(Line_Profit), 2) FROM sales"
        ).fetchone()
        orders = conn.execute("SELECT COUNT(DISTINCT Order_ID) FROM sales").fetchone()[0]
    finally:
        conn.close()

    print(f"Built {DB.relative_to(ROOT)} ({DB.stat().st_size / 1e6:.2f} MB)")
    for name, count in counts.items():
        print(f"  {name:<10} {count:>7,}")
    print(f"  {'orders':<10} {orders:>7,}")
    print(f"  revenue    ${revenue:,.2f}")
    print(f"  profit     ${profit:,.2f}")


if __name__ == "__main__":
    main()