"""SQLite connection, query helpers, and database bootstrap."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Sequence

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "smartmart.db"
CLEAN_DIR = ROOT / "data" / "clean"
SCHEMA_PATH = ROOT / "sql" / "schema.sql"

TABLES = ("customers", "products", "sales")  # dimension tables first: FK order


def build_database(path: Path | str = DB_PATH, *, overwrite: bool = False) -> Path:
    """Load the clean CSVs into SQLite, building the file only when needed."""
    path = Path(path)
    if path.exists():
        if not overwrite:
            return path
        path.unlink()

    conn = sqlite3.connect(path)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        for name in TABLES:
            frame = pd.read_csv(
                CLEAN_DIR / f"{name}.csv",
                dtype={"Customer_ID": str, "Product_ID": str},
            )
            frame.to_sql(name, conn, if_exists="append", index=False)
        conn.commit()
    finally:
        conn.close()
    return path


@contextmanager
def connect(path: Path | str = DB_PATH) -> Iterator[sqlite3.Connection]:
    """Open a read-only connection so the dashboard can never mutate the data."""
    build_database(path)
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def query(sql: str, params: Sequence[Any] = ()) -> pd.DataFrame:
    """Run a SELECT and return a DataFrame."""
    with connect() as conn:
        return pd.read_sql_query(sql, conn, params=tuple(params))


def scalar(sql: str, params: Sequence[Any] = ()) -> Any:
    """Run a SELECT and return the first column of the first row."""
    with connect() as conn:
        row = conn.execute(sql, tuple(params)).fetchone()
    return None if row is None else row[0]
