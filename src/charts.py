"""Plotly chart builders for the Streamlit dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px

BLUE = "#2563eb"
RED = "#dc2626"
GREEN = "#059669"


def revenue_trend(df: pd.DataFrame):
    fig = px.line(df, x="Year_Month", y="Revenue", markers=True)
    fig.update_traces(line_color=BLUE)
    fig.update_layout(
        title="Monthly revenue", height=360, xaxis_title=None, yaxis_title="Revenue (USD)",
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def bar_breakdown(df: pd.DataFrame, dimension: str, measure: str = "Revenue", title: str | None = None):
    fig = px.bar(df, x=dimension, y=measure, text_auto=".3s", color_discrete_sequence=[BLUE])
    fig.update_layout(
        title=title or f"{measure} by {dimension}", height=360, xaxis_title=None,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def ranked_bar(df: pd.DataFrame, label: str, value: str = "Revenue", title: str = ""):
    fig = px.bar(df, x=value, y=label, orientation="h", text_auto=".3s",
                 color_discrete_sequence=[BLUE])
    fig.update_layout(
        title=title, height=400, xaxis_title=value, yaxis_title=None,
        yaxis=dict(autorange="reversed"), margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def profit_bar(df: pd.DataFrame, dimension: str = "Discount_Band", title: str = "Profit by discount band"):
    fig = px.bar(df, x=dimension, y="Profit", text_auto=".3s", color="Profit",
                 color_continuous_scale=[RED, "#e5e7eb", GREEN])
    fig.update_layout(
        title=title, height=360, xaxis_title=None, coloraxis_showscale=False,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def cohort_bars(df: pd.DataFrame):
    fig = px.bar(df, x="Year", y="Revenue", color="Customer_Type", barmode="group",
                 color_discrete_sequence=[BLUE, "#93c5fd"])
    fig.update_layout(
        title="Revenue: new vs repeat customers", height=360, xaxis_title=None,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig