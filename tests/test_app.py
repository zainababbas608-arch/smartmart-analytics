"""Dashboard chart and rendering tests."""

from __future__ import annotations

from pathlib import Path

from src import charts, kpis

ROOT = Path(__file__).resolve().parents[1]


def test_chart_builders_render():
    assert len(charts.revenue_trend(kpis.kpi("monthly_trend")).data) == 1
    assert len(charts.bar_breakdown(kpis.kpi("category_performance"), "Category").data) == 1
    assert len(charts.ranked_bar(kpis.kpi("top_products"), "Product_Name").data) == 1
    assert len(charts.profit_bar(kpis.kpi("discount_impact")).data) == 1
    assert len(charts.cohort_bars(kpis.kpi("new_vs_repeat_by_year")).data) >= 1


def test_app_renders_without_exception():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()

    assert not at.exception
    assert at.title[0].value == "SmartMart Retail Analytics"
    assert len(at.metric) == 7  # six KPI cards plus the repeat-rate metric
