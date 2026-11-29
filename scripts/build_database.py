"""Build the SQLite database from cleaned CSV files."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.db import DB_PATH, TABLES, build_database, connect  # noqa: E402


def main() -> None:
    build_database(overwrite=True)

    with connect() as conn:
        counts = {
            table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in TABLES
        }
        revenue, profit = conn.execute(
            "SELECT ROUND(SUM(Line_Revenue), 2), ROUND(SUM(Line_Profit), 2) FROM sales"
        ).fetchone()
        orders = conn.execute("SELECT COUNT(DISTINCT Order_ID) FROM sales").fetchone()[0]

    print(f"Built {DB_PATH.relative_to(ROOT)} ({DB_PATH.stat().st_size / 1e6:.2f} MB)")
    for name, count in counts.items():
        print(f"  {name:<10} {count:>7,}")
    print(f"  {'orders':<10} {orders:>7,}")
    print(f"  revenue    ${revenue:,.2f}")
    print(f"  profit     ${profit:,.2f}")


if __name__ == "__main__":
    main()
