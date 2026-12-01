"""SmartMart Retail Analytics — Streamlit dashboard."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import src.charts as charts
import src.kpis as kpis

st.set_page_config(
    page_title="SmartMart Retail Analytics",
    page_icon="🛒",
    layout="wide",
)

CSS = """
<style>
.block-container { padding-top: 1.4rem; padding-bottom: 2.5rem; max-width: 1380px; }
[data-testid="stAppDeployButton"] { display: none; }
[data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #e8edf4; }

.hero {
    background: linear-gradient(120deg, #1d4ed8 0%, #2563eb 48%, #0ea5e9 100%);
    border-radius: 18px; padding: 24px 28px; margin-bottom: 20px;
    box-shadow: 0 12px 28px rgba(37, 99, 235, .20);
}
.hero h1 { color: #ffffff; font-size: 1.7rem; margin: 0; letter-spacing: -.02em; }
.hero p { color: #dbeafe; margin: .45rem 0 0; font-size: .86rem; }

.brand { display: flex; align-items: center; gap: 8px; font-size: 1.05rem; font-weight: 700; color: #0f172a; }

.kpi-row { display: flex; flex-wrap: wrap; gap: 12px; }
.kpi {
    flex: 1 1 158px; min-width: 0; box-sizing: border-box;
    background: #ffffff; border: 1px solid #e6ebf3; border-radius: 14px;
    padding: 14px 16px; box-shadow: 0 1px 2px rgba(15, 23, 42, .05);
}
.kpi-top { display: flex; align-items: center; gap: 6px; min-width: 0; }
.kpi-icon { font-size: .95rem; }
.kpi-label {
    color: #64748b; font-size: .7rem; font-weight: 600;
    letter-spacing: .05em; text-transform: uppercase; white-space: nowrap;
}
.kpi-value {
    color: #0f172a; font-size: 1.45rem; font-weight: 700; line-height: 1.3;
    margin-top: .35rem; white-space: nowrap; letter-spacing: -.02em;
}
.kpi-note { color: #94a3b8; font-size: .74rem; margin-top: .1rem; white-space: nowrap; }

.stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid #e8edf4; }
.stTabs [data-baseweb="tab"] {
    border-radius: 10px 10px 0 0; padding: 8px 16px; height: auto;
}
.stTabs [aria-selected="true"] { background: #eef4ff; color: #1d4ed8; }

[data-testid="stMarkdownContainer"] h5 {
    font-size: .95rem; font-weight: 650; margin: 0 0 .35rem; letter-spacing: -.01em;
}
[data-testid="stCaptionContainer"] { color: #94a3b8; }
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

PLOTLY = {"displayModeBar": False, "responsive": True}


@st.cache_data
def load_data() -> pd.DataFrame:
    return kpis.load_enriched()


def kpi_row(items: list[tuple[str, str, str, str]]) -> None:
    cards = "".join(
        f'<div class="kpi"><div class="kpi-top"><span class="kpi-icon">{icon}</span>'
        f'<span class="kpi-label">{label}</span></div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-note">{note}</div></div>'
        for icon, label, value, note in items
    )
    st.markdown(f'<div class="kpi-row">{cards}</div>', unsafe_allow_html=True)


def chart(fig) -> None:
    st.plotly_chart(fig, width="stretch", config=PLOTLY)


def money(label: str):
    return st.column_config.NumberColumn(label, format="dollar")


def margin(label: str = "Margin"):
    return st.column_config.ProgressColumn(
        label, format="percent", min_value=0.0, max_value=1.0
    )


df = load_data()

st.markdown(
    '<div class="hero"><h1>SmartMart Retail Analytics</h1>'
    "<p>9,994 US order lines · Jan 2014 – Dec 2017 · SQLite + SQL KPIs</p></div>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown('<div class="brand">🛒 <span>SmartMart</span></div>', unsafe_allow_html=True)
    st.caption("Retail analytics dashboard")
    st.write("")

    st.markdown("**Filters**")
    years = st.multiselect(
        "Year", sorted(df["Sale_Year"].unique()), key="f_years", placeholder="All years"
    )
    regions = st.multiselect(
        "Region", sorted(df["Region"].unique()), key="f_regions", placeholder="All regions"
    )
    categories = st.multiselect(
        "Category",
        sorted(df["Category"].unique()),
        key="f_categories",
        placeholder="All categories",
    )
    segments = st.multiselect(
        "Segment", sorted(df["Segment"].unique()), key="f_segments", placeholder="All segments"
    )

    if st.button("Reset filters", width="stretch"):
        for key in ("f_years", "f_regions", "f_categories", "f_segments"):
            st.session_state[key] = []
        st.rerun()

slice_df = kpis.filter_slice(
    df, years=years, regions=regions, categories=categories, segments=segments
)

with st.sidebar:
    st.write("")
    st.progress(
        len(slice_df) / len(df),
        text=f"Showing **{len(slice_df):,}** of {len(df):,} order lines",
    )
    st.divider()
    st.caption("Source: Kaggle Superstore dataset")

if slice_df.empty:
    st.info("No rows match these filters. Clear a filter or reset to see data.", icon="🔍")
    st.stop()

with kpis.session(slice_df) as run:
    overview = run("kpi_overview").iloc[0]
    trend = run("monthly_trend")
    by_category = run("category_performance")
    by_region = run("region_performance")
    by_segment = run("segment_performance")
    by_state = run("state_performance")
    top_products = run("top_products")
    losers = run("loss_making_products")
    cohort = run("new_vs_repeat_by_year")
    repeat = run("repeat_rate").iloc[0]
    top_customers = run("top_customers")
    discounts = run("discount_impact")

kpi_row(
    [
        ("💰", "Revenue", f"${overview['Revenue']:,.0f}", f"{int(overview['Orders']):,} orders"),
        ("📈", "Profit", f"${overview['Profit']:,.0f}", f"{overview['Margin_Rate']:.1%} margin"),
        ("🧮", "Margin", f"{overview['Margin_Rate']:.1%}", "profit ÷ revenue"),
        ("🧾", "Orders", f"{int(overview['Orders']):,}", f"{int(overview['Lines']):,} lines"),
        ("🛒", "Avg order", f"${overview['Avg_Order_Value']:,.0f}", f"{int(overview['Units']):,} units"),
        ("🏷️", "Avg discount", f"{overview['Avg_Discount']:.1%}", "per line"),
    ]
)

st.write("")

tab_overview, tab_products, tab_geo, tab_customers, tab_discounts = st.tabs(
    ["📈 Overview", "🛍️ Products", "🗺️ Geo", "👥 Customers", "🏷️ Discounts"]
)

with tab_overview:
    with st.container(border=True):
        st.markdown("##### Revenue & profit trend")
        st.caption("Monthly totals across the selected slice")
        chart(charts.revenue_trend(trend))

    left, right = st.columns(2, gap="medium")
    with left:
        with st.container(border=True):
            st.markdown("##### Category mix")
            chart(charts.category_donut(by_category))
    with right:
        with st.container(border=True):
            st.markdown("##### Revenue by region")
            chart(charts.region_bar(by_region))

with tab_products:
    limit = st.slider("Products to show", 5, 10, 8)
    shown = top_products.head(limit).copy()
    shown["Label"] = shown["Product_Name"].map(
        lambda s: s if len(s) <= 30 else s[:29].rstrip() + "…"
    )

    with st.container(border=True):
        st.markdown("##### Top products by revenue")
        chart(charts.ranked_bar(shown, "Label", hover="Product_Name"))

    left, right = st.columns(2, gap="medium")
    with left:
        st.markdown("##### Top 10 by revenue")
        st.dataframe(
            top_products[
                ["Product_Name", "Category", "Units", "Revenue", "Profit", "Margin_Rate"]
            ],
            width="stretch",
            hide_index=True,
            column_config={
                "Product_Name": st.column_config.TextColumn("Product", width="large"),
                "Revenue": money("Revenue"),
                "Profit": money("Profit"),
                "Margin_Rate": margin(),
            },
        )
    with right:
        st.markdown("##### Loss-making products")
        st.dataframe(
            losers[["Product_Name", "Category", "Units", "Revenue", "Profit"]],
            width="stretch",
            hide_index=True,
            column_config={
                "Product_Name": st.column_config.TextColumn("Product", width="large"),
                "Revenue": money("Revenue"),
                "Profit": money("Profit"),
            },
        )

with tab_geo:
    with st.container(border=True):
        st.markdown("##### Revenue by state")
        st.caption("Hover for exact revenue · grouped by region")
        chart(charts.state_treemap(by_state))

    st.markdown("##### State detail")
    st.dataframe(
        by_state,
        width="stretch",
        hide_index=True,
        column_config={
            "Revenue": money("Revenue"),
            "Profit": money("Profit"),
            "Margin_Rate": margin(),
        },
    )

with tab_customers:
    left, right = st.columns(2, gap="medium")
    with left:
        with st.container(border=True):
            st.markdown("##### New vs repeat customers")
            chart(charts.cohort_bars(cohort))
    with right:
        with st.container(border=True):
            st.markdown("##### Revenue by segment")
            chart(
                charts.bar_breakdown(
                    by_segment, "Segment", colors=charts.SEGMENT_COLORS
                )
            )

    kpi_row(
        [
            ("👥", "Customers", f"{int(repeat['Customers']):,}", "in selected slice"),
            (
                "🔁",
                "Repeat rate",
                f"{repeat['Repeat_Rate']:.1%}",
                f"{int(repeat['Repeat_Customers']):,} repeat buyers",
            ),
            (
                "💵",
                "Revenue / customer",
                f"${overview['Revenue'] / repeat['Customers']:,.0f}",
                f"{overview['Orders'] / repeat['Customers']:.1f} orders each",
            ),
        ]
    )
    st.write("")

    st.markdown("##### Top customers")
    st.dataframe(
        top_customers,
        width="stretch",
        hide_index=True,
        column_config={
            "Customer_Name": st.column_config.TextColumn("Customer", width="medium"),
            "Revenue": money("Revenue"),
            "Profit": money("Profit"),
        },
    )

with tab_discounts:
    with st.container(border=True):
        st.markdown("##### Profit by discount band")
        st.caption("Bars below zero are loss-making discount levels")
        chart(charts.profit_bar(discounts))

    st.dataframe(
        discounts,
        width="stretch",
        hide_index=True,
        column_config={
            "Revenue": money("Revenue"),
            "Profit": money("Profit"),
            "Margin_Rate": margin(),
        },
    )

with st.expander(f"Filtered order lines ({len(slice_df):,})"):
    st.download_button(
        "Download filtered rows (CSV)",
        slice_df.to_csv(index=False).encode("utf-8"),
        file_name="smartmart_filtered.csv",
        mime="text/csv",
    )
    st.dataframe(
        slice_df[
            [
                "Sale_Date",
                "Order_ID",
                "Customer_Name",
                "Product_Name",
                "Region",
                "Category",
                "Quantity",
                "Discount",
                "Line_Revenue",
                "Line_Profit",
            ]
        ].head(500),
        width="stretch",
        hide_index=True,
        column_config={
            "Line_Revenue": money("Revenue"),
            "Line_Profit": money("Profit"),
        },
    )

st.caption("Data: Kaggle Superstore · Streamlit + SQLite · amounts in USD")
