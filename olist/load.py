"""Read the raw Olist CSV files. Raw files are never written to."""

import pandas as pd

from . import config


def load_raw(name: str) -> pd.DataFrame:
    path = config.data_file(name)
    df = pd.read_csv(path, low_memory=False)
    df.columns = [c.replace("\ufeff", "") for c in df.columns]
    return df


def load_all() -> dict[str, pd.DataFrame]:
    return {name: load_raw(name) for name in config.FILES}


def load_processed() -> dict[str, pd.DataFrame]:
    """Load the cleaned parquet tables written by clean.build()."""
    if not config.PROCESSED_DIR.exists():
        raise FileNotFoundError(
            f"{config.PROCESSED_DIR} not found. Run `python run_all.py` first."
        )
    return {
        path.stem: pd.read_parquet(path)
        for path in sorted(config.PROCESSED_DIR.glob("*.parquet"))
    }


def parse_dates(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    out = df.copy()
    for column in columns:
        if column in out.columns:
            out[column] = pd.to_datetime(out[column], errors="coerce")
    return out
