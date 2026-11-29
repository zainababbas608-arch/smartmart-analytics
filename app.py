"""Streamlit dashboard for SmartMart Retail Analytics."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import src.charts as charts
import src.kpis as kpis

st.set_page_config(page_title="SmartMart Retail Analytics", page_icon="🛒", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    return kpis.load_enriched()


df = load_data()

st.title("SmartMart Retail Analytics")
st.caption("Superstore dataset · 9,994 order lines · Jan 2014 – Dec 2017")

with st.sidebar:
    st.header("Filters")
    years = st.multiselect("Year", sorted(df["Sale_Year"].unique()))
    regions = st.multiselect("Region", sorted(df["Region"].unique()))
    categories = st.multiselect("Category", sorted(df["Category"].unique()))
    segments = st.multiselect("Segment", sorted(df["Segment"].unique()))
    st.caption("Leave empty to include everything.")

slice_df = kpis.filter_slice(
    df, years=years, regions=regions, categories=categories, segments=segments
)

if slice_df.empty:
    st.warning("No rows match the selected filters.")
    st.stop()

with kpis.session(slice_df) as run:
    overview = run("kpi_overview").iloc[0]
    trend = run("monthly_trend")
    by_category = run("category_performance")
    by_region = run("region_performance")
    by_segment = run("segment_performance")
    top_products = run("top_products")
    losers = run("loss_making_products")
    by_state = run("state_performance")
    cohort = run("new_vs_repeat_by_year")
    repeat = run("repeat_rate").iloc[0]
    top_customers = run("top_customers")
    discounts = run("discount_impact")

cols = st.columns(6)
cols[0].metric("Revenue", f"${overview['Revenue']:,.0f}")
cols[1].metric("Profit", f"${overview['Profit']:,.0f}")
cols[2].metric("Gross margin", f"{overview['Margin_Rate']:.1%}")
cols[3].metric("Orders", f"{overview['Orders']:,}")
cols[4].metric("Avg order value", f"${overview['Avg_Order_Value']:,.0f}")
cols[5].metric("Units", f"{overview['Units']:,}")

tab_overview, tab_products, tab_geo, tab_customers, tab_discounts = st.tabs(
    ["Overview", "Products", "Geography", "Customers", "Discounts"]
)

with tab_overview:
    st.plotly_chart(charts.revenue_trend(trend), use_container_width=True)
    left, right = st.columns(2)
    with left:
        st.plotly_chart(charts.bar_breakdown(by_category, "Category"), use_container_width=True)
    with right:
        st.plotly_chart(charts.bar_breakdown(by_region, "Region"), use_container_width=True)

with tab_products:
    st.plotly_chart(
        charts.ranked_bar(top_products, "Product_Name", title="Top 10 products by revenue"),
        use_container_width=True,
    )
    st.subheader("Top 10 by revenue")
    st.dataframe(top_products, use_container_width=True, hide_index=True)
    st.subheader("Loss-making products")
    st.dataframe(losers, use_container_width=True, hide_index=True)

with tab_geo:
    st.plotly_chart(
        charts.bar_breakdown(by_region, "Region", title="Revenue by region"),
        use_container_width=True,
    )
    st.subheader("State performance")
    st.dataframe(by_state, use_container_width=True, hide_index=True)

with tab_customers:
    left, right = st.columns(2)
    with left:
        st.plotly_chart(charts.cohort_bars(cohort), use_container_width=True)
    with right:
        st.plotly_chart(charts.bar_breakdown(by_segment, "Segment"), use_container_width=True)
    st.metric("Repeat customer rate", f"{repeat['Repeat_Rate']:.1%}")
    st.subheader("Top customers")
    st.dataframe(top_customers, use_container_width=True, hide_index=True)

with tab_discounts:
    st.plotly_chart(charts.profit_bar(discounts), use_container_width=True)
    st.dataframe(discounts, use_container_width=True, hide_index=True)

with st.expander("Filtered rows (first 500)"):
    st.dataframe(
        slice_df[[
            "Sale_Date", "Order_ID", "Customer_Name", "Product_Name",
            "Region", "Category", "Quantity", "Discount", "Line_Revenue", "Line_Profit",
        ]].head(500),
        use_container_width=True,
        hide_index=True,
    )