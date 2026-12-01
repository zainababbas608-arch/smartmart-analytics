"""Plotly chart builders for the Streamlit dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

BLUE = "#2563eb"
SKY = "#0ea5e9"
GREEN = "#10b981"
AMBER = "#f59e0b"
RED = "#ef4444"
SLATE = "#64748b"

CATEGORY_COLORS = {"Technology": BLUE, "Furniture": SKY, "Office Supplies": GREEN}
SEGMENT_COLORS = {"Consumer": BLUE, "Corporate": SKY, "Home Office": GREEN}
REGION_COLORS = {"East": BLUE, "West": SKY, "Central": GREEN, "South": AMBER}


def _style(fig, height: int = 320, legend: bool = False):
    fig.update_layout(
        height=height,
        margin=dict(l=4, r=4, t=4, b=4),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="system-ui, -apple-system, Segoe UI, sans-serif",
            size=12,
            color="#334155",
        ),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#e2e8f0", font_size=12),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, title=None, linecolor="#e8edf4")
    fig.update_yaxes(gridcolor="#eef2f7", zeroline=False, title=None)
    return fig


def _month_ticks(labels: pd.Series, step: int = 6):
    values = list(labels)
    ticks = values[::step]
    text = [pd.to_datetime(f"{t}-01").strftime("%b %Y") for t in ticks]
    return ticks, text


def revenue_trend(df: pd.DataFrame):
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["Year_Month"],
            y=df["Revenue"],
            name="Revenue",
            mode="lines",
            fill="tozeroy",
            line=dict(color=BLUE, width=2.2, shape="spline", smoothing=0.6),
            fillcolor="rgba(37, 99, 235, 0.10)",
            hovertemplate="Revenue $%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["Year_Month"],
            y=df["Profit"],
            name="Profit",
            mode="lines",
            line=dict(color=GREEN, width=2, dash="dot", shape="spline", smoothing=0.6),
            hovertemplate="Profit $%{y:,.0f}<extra></extra>",
        )
    )
    ticks, text = _month_ticks(df["Year_Month"])
    fig.update_xaxes(type="category", tickmode="array", tickvals=ticks, ticktext=text)
    fig.update_yaxes(tickprefix="$", tickformat="~s")
    fig.update_layout(hovermode="x unified")
    return _style(fig, height=340, legend=True)


def category_donut(df: pd.DataFrame):
    total = float(df["Revenue"].sum())
    data = df.copy()
    share = data["Revenue"] / total
    data["Label"] = (
        data["Category"] + " · " + (share * 100).round(1).map("{:.1f}%".format)
    )
    fig = px.pie(
        data,
        names="Label",
        values="Revenue",
        hole=0.66,
        color="Category",
        color_discrete_map=CATEGORY_COLORS,
    )
    fig.update_traces(
        textinfo="none",
        marker=dict(line=dict(color="#ffffff", width=2)),
        hovertemplate="%{label}<br>$%{value:,.0f}<extra></extra>",
    )
    fig.add_annotation(
        text=(
            f"<b>${total / 1e6:.2f}M</b>"
            "<br><span style='font-size:11px;color:#64748b'>revenue</span>"
        ),
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=19, color="#0f172a"),
    )
    return _style(fig, height=300, legend=True)


def region_bar(df: pd.DataFrame):
    fig = px.bar(
        df,
        x="Revenue",
        y="Region",
        orientation="h",
        color="Region",
        color_discrete_map=REGION_COLORS,
        hover_data={"Orders": True, "Margin_Rate": ":.1%", "Revenue": ":.0f"},
    )
    fig.update_traces(cliponaxis=False)
    fig.update_xaxes(
        range=[0, float(df["Revenue"].max()) * 1.08], tickprefix="$", tickformat="~s"
    )
    fig.update_yaxes(categoryorder="total ascending", tickfont=dict(size=12))
    return _style(fig, height=300)


def ranked_bar(
    df: pd.DataFrame, label: str, value: str = "Revenue", hover: str | None = None
):
    fig = px.bar(
        df.sort_values(value),
        x=value,
        y=label,
        orientation="h",
        hover_name=hover,
        hover_data={"Profit": ":.0f"} if "Profit" in df.columns else None,
    )
    fig.update_traces(marker_color=BLUE, cliponaxis=False)
    fig.update_xaxes(
        range=[0, float(df[value].max()) * 1.06], tickprefix="$", tickformat="~s"
    )
    fig.update_yaxes(tickfont=dict(size=11), automargin=True)
    return _style(fig, height=max(300, 36 * len(df)))


def bar_breakdown(df: pd.DataFrame, dimension: str, measure: str = "Revenue", colors=None):
    fig = px.bar(
        df,
        x=measure,
        y=dimension,
        orientation="h",
        color=dimension,
        color_discrete_map=colors,
        hover_data={"Margin_Rate": ":.1%"} if "Margin_Rate" in df.columns else None,
    )
    fig.update_traces(cliponaxis=False)
    fig.update_xaxes(tickprefix="$", tickformat="~s")
    fig.update_yaxes(categoryorder="total ascending", tickfont=dict(size=12))
    return _style(fig, height=300)


def state_treemap(df: pd.DataFrame):
    fig = px.treemap(
        df,
        path=[px.Constant("United States"), "Region", "State"],
        values="Revenue",
        color="Revenue",
        color_continuous_scale=["#dbeafe", "#60a5fa", "#1d4ed8"],
    )
    fig.update_traces(
        texttemplate="%{label}<br>$%{value:,.0f}",
        marker=dict(line=dict(color="#ffffff", width=1)),
        hovertemplate="%{label}<br>$%{value:,.0f}<extra></extra>",
    )
    fig.update_layout(coloraxis_showscale=False)
    return _style(fig, height=420)


def cohort_bars(df: pd.DataFrame):
    fig = px.bar(
        df,
        x="Year",
        y="Revenue",
        color="Customer_Type",
        barmode="stack",
        color_discrete_map={"New": BLUE, "Repeat": SKY},
    )
    fig.update_xaxes(type="category")
    fig.update_yaxes(tickprefix="$", tickformat="~s")
    return _style(fig, height=300, legend=True)


def profit_bar(df: pd.DataFrame):
    data = df.copy()
    data["Result"] = data["Profit"].ge(0).map({True: "Profitable", False: "Loss"})
    fig = px.bar(
        data,
        x="Discount_Band",
        y="Profit",
        color="Result",
        color_discrete_map={"Profitable": GREEN, "Loss": RED},
        category_orders={"Discount_Band": list(data["Discount_Band"])},
    )
    fig.add_hline(y=0, line=dict(color="#cbd5e1", width=1))
    fig.update_xaxes(type="category", title=None)
    fig.update_yaxes(tickprefix="$", tickformat="~s")
    return _style(fig, height=320, legend=True)
