"""Reconcile SQL KPI totals against the cleaned CSV and the quality summary."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import kpis  # noqa: E402


def fmt(value: float) -> str:
    value = float(value)
    return f"{value:,.0f}" if value.is_integer() else f"{value:,.2f}"


def main() -> int:
    summary = json.loads((ROOT / "data" / "quality" / "summary.json").read_text(encoding="utf-8"))
    sales = pd.read_csv(ROOT / "data" / "clean" / "sales.csv")
    overview = kpis.kpi("kpi_overview").iloc[0]

    checks = {
        "revenue": (overview["Revenue"], sales["Line_Revenue"].sum(), summary["totals"]["revenue"]),
        "profit": (overview["Profit"], sales["Line_Profit"].sum(), summary["totals"]["profit"]),
        "units": (overview["Units"], sales["Quantity"].sum(), summary["totals"]["units"]),
        "lines": (overview["Lines"], len(sales), summary["clean"]["sales"]),
        "orders": (overview["Orders"], sales["Order_ID"].nunique(), summary["clean"]["orders"]),
    }

    failed = False
    print(f"{'metric':<10}{'sql':>14}{'csv':>14}{'summary':>14}  status")
    for name, (sql_value, csv_value, summary_value) in checks.items():
        ok = (
            abs(float(sql_value) - float(csv_value)) < 0.01
            and abs(float(sql_value) - float(summary_value)) < 0.01
        )
        failed |= not ok
        print(
            f"{name:<10}{fmt(sql_value):>14}{fmt(csv_value):>14}{fmt(summary_value):>14}"
            f"  {'OK' if ok else 'MISMATCH'}"
        )

    print("\nAll totals reconcile." if not failed else "\nReconciliation FAILED.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
