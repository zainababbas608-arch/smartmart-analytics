"""SQLite connection and query helpers."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Sequence

import pandas as pd

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "smartmart.db"


@contextmanager
def connect(path: Path | str = DB_PATH) -> Iterator[sqlite3.Connection]:
    """Open a read-only connection so the dashboard can never mutate the data."""
    if not Path(path).exists():
        raise FileNotFoundError(f"Database not found: {path}. Run scripts/build_database.py")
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