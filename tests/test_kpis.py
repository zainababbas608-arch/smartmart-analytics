"""SQL KPI accuracy and data-integrity tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src import kpis
from src.db import query

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = json.loads((ROOT / "data" / "quality" / "summary.json").read_text(encoding="utf-8"))
TOTALS = SUMMARY["totals"]


def test_query_registry_is_loaded():
    assert len(kpis.QUERIES) >= 15
    assert {"kpi_overview", "monthly_trend", "top_products"} <= set(kpis.QUERIES)


def test_overview_matches_quality_summary():
    row = kpis.kpi("kpi_overview").iloc[0]
    assert row["Revenue"] == pytest.approx(TOTALS["revenue"], abs=0.01)
    assert row["Profit"] == pytest.approx(TOTALS["profit"], abs=0.01)
    assert row["Units"] == TOTALS["units"]
    assert row["Orders"] == SUMMARY["clean"]["orders"]
    assert row["Lines"] == SUMMARY["clean"]["sales"]
    assert row["Margin_Rate"] == pytest.approx(TOTALS["margin_pct"] / 100, abs=1e-4)


def test_dimension_counts_match_summary():
    df = kpis.load_enriched()
    assert df["Customer_ID"].nunique() == SUMMARY["clean"]["customers"]
    assert df["Product_ID"].nunique() == SUMMARY["clean"]["products"]


def test_monthly_trend_covers_every_month():
    trend = kpis.kpi("monthly_trend")
    assert len(trend) == 48
    assert trend["Year_Month"].is_monotonic_increasing
    # monthly_sales rounds each month to the cent, so allow sub-dollar drift
    assert trend["Revenue"].sum() == pytest.approx(TOTALS["revenue"], abs=0.5)


def test_breakdowns_reconcile_to_total():
    for name in (
        "category_performance",
        "region_performance",
        "segment_performance",
        "ship_mode_performance",
    ):
        assert kpis.kpi(name)["Revenue"].sum() == pytest.approx(TOTALS["revenue"], abs=0.01), name


def test_database_integrity():
    assert query("PRAGMA foreign_key_check").empty
    assert query("SELECT COUNT(*) AS n FROM sales WHERE Quantity <= 0").iloc[0]["n"] == 0
    assert query("SELECT COUNT(*) AS n FROM sales WHERE Discount < 0 OR Discount > 1").iloc[0]["n"] == 0
    assert query("SELECT COUNT(*) AS n FROM sales WHERE Ship_Date < Sale_Date").iloc[0]["n"] == 0


def test_filtered_session_matches_pandas():
    df = kpis.load_enriched()
    east = kpis.filter_slice(df, regions=["East"])
    with kpis.session(east) as run:
        revenue = run("kpi_overview").iloc[0]["Revenue"]
    assert revenue == pytest.approx(east["Line_Revenue"].sum(), abs=0.01)


def test_filters_compose():
    df = kpis.load_enriched()
    slice_df = kpis.filter_slice(
        df, years=[2017], regions=["West"], categories=["Furniture"]
    )
    assert not slice_df.empty
    assert set(slice_df["Sale_Year"]) == {2017}
    assert set(slice_df["Region"]) == {"West"}
    assert set(slice_df["Category"]) == {"Furniture"}


def test_unmatched_filter_returns_empty():
    assert kpis.filter_slice(kpis.load_enriched(), regions=["Nowhere"]).empty
