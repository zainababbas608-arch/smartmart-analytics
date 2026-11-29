"""Named KPI queries plus filtered, in-memory query sessions."""

from __future__ import annotations

import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Iterator, Sequence

import pandas as pd

from src.db import query

ROOT = Path(__file__).resolve().parents[1]
QUERY_FILE = ROOT / "sql" / "kpi_queries.sql"
SCHEMA_FILE = ROOT / "sql" / "schema.sql"

_QUERY_RE = re.compile(r"--\s*name:\s*(\w+)\s*\n(.*?)(?=\n--\s*name:|\Z)", re.S)
QUERIES: dict[str, str] = {
    name: sql.strip().rstrip(";")
    for name, sql in _QUERY_RE.findall(QUERY_FILE.read_text(encoding="utf-8"))
}

SALES_COLUMNS = [
    "Sale_Line_ID", "Order_ID", "Sale_Date", "Ship_Date", "Ship_Mode",
    "Customer_ID", "Product_ID", "Quantity", "Discount",
    "Line_Revenue", "Line_Cost", "Line_Profit",
]
CUSTOMER_COLUMNS = ["Customer_ID", "Customer_Name", "Segment", "City", "State", "Region"]
PRODUCT_COLUMNS = ["Product_ID", "Product_Name", "Category", "Sub_Category"]


def kpi(name: str, params: Sequence = ()) -> pd.DataFrame:
    """Run one named query against the built database."""
    return query(_sql(name), params)


def load_enriched() -> pd.DataFrame:
    """Every order line with customer and product attributes attached."""
    return query("SELECT * FROM sales_enriched")


def filter_slice(
    df: pd.DataFrame,
    *,
    years: Sequence = (),
    regions: Sequence = (),
    categories: Sequence = (),
    segments: Sequence = (),
) -> pd.DataFrame:
    mask = pd.Series(True, index=df.index)
    for values, column in (
        (years, "Sale_Year"),
        (regions, "Region"),
        (categories, "Category"),
        (segments, "Segment"),
    ):
        if len(values):
            mask &= df[column].isin(values)
    return df.loc[mask].copy()


@contextmanager
def session(enriched: pd.DataFrame) -> Iterator[Callable[..., pd.DataFrame]]:
    """Run the same SQL against a filtered slice, using an in-memory database."""
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
    try:
        enriched[CUSTOMER_COLUMNS].drop_duplicates("Customer_ID").to_sql(
            "customers", conn, if_exists="append", index=False
        )
        enriched[PRODUCT_COLUMNS].drop_duplicates("Product_ID").to_sql(
            "products", conn, if_exists="append", index=False
        )
        enriched[SALES_COLUMNS].to_sql("sales", conn, if_exists="append", index=False)

        def run(name: str, params: Sequence = ()) -> pd.DataFrame:
            return pd.read_sql_query(_sql(name), conn, params=tuple(params))

        yield run
    finally:
        conn.close()


def _sql(name: str) -> str:
    try:
        return QUERIES[name]
    except KeyError as exc:
        raise KeyError(f"Unknown KPI: {name}") from exc