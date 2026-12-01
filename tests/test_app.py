"""Dashboard chart and rendering tests."""

from __future__ import annotations

from pathlib import Path

from src import charts, kpis

ROOT = Path(__file__).resolve().parents[1]


def test_chart_builders_render():
    assert len(charts.revenue_trend(kpis.kpi("monthly_trend")).data) == 2
    assert len(charts.category_donut(kpis.kpi("category_performance")).data) >= 1
    assert len(charts.region_bar(kpis.kpi("region_performance")).data) >= 1
    assert len(charts.ranked_bar(kpis.kpi("top_products"), "Product_Name").data) == 1
    assert len(charts.bar_breakdown(kpis.kpi("segment_performance"), "Segment").data) >= 1
    assert len(charts.state_treemap(kpis.kpi("state_performance")).data) == 1
    assert len(charts.cohort_bars(kpis.kpi("new_vs_repeat_by_year")).data) >= 1
    assert len(charts.profit_bar(kpis.kpi("discount_impact")).data) >= 1


def test_app_renders_without_exception():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=90).run()

    assert not at.exception
    assert len(at.tabs) == 5
    assert any("SmartMart Retail Analytics" in item.value for item in at.markdown)
    assert len(at.dataframe) >= 5
    assert len(at.get("plotly_chart")) >= 6
