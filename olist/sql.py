"""Build the SQLite database and run the named SQL queries."""

import re
import sqlite3
from pathlib import Path

import pandas as pd

from . import config

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"
DATE_COLUMNS = config.ORDER_DATE_COLS


def _table_columns(conn: sqlite3.Connection, table: str) -> list[str]:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return [row[1] for row in rows]


def build(frames: dict[str, pd.DataFrame], db_path: Path | None = None) -> Path:
    """Load the cleaned frames into a fresh SQLite file."""
    db_path = db_path or config.DB_PATH
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.unlink(missing_ok=True)

    with sqlite3.connect(db_path) as conn:
        conn.executescript((SQL_DIR / "schema.sql").read_text(encoding="utf-8"))
        for table, frame in frames.items():
            columns = [c for c in _table_columns(conn, table) if c in frame.columns]
            if not columns:
                continue
            rows = frame[columns].copy()
            for column in DATE_COLUMNS:
                if column in rows.columns:
                    rows[column] = pd.to_datetime(rows[column]).dt.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
            rows.to_sql(table, conn, if_exists="append", index=False, chunksize=50_000)
    return db_path


def queries() -> dict[str, str]:
    text = (SQL_DIR / "queries.sql").read_text(encoding="utf-8")
    found = re.findall(r"-- name: (\w+)\n(.*?)(?=\n-- name: |\Z)", text, re.S)
    return {name: body.strip().rstrip(";") for name, body in found}


def run(db_path: Path | None = None) -> dict[str, pd.DataFrame]:
    db_path = db_path or config.DB_PATH
    with sqlite3.connect(db_path) as conn:
        return {name: pd.read_sql(sql, conn) for name, sql in queries().items()}
