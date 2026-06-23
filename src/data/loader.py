"""
Chunked CSV loading utilities for large RetailRocket files.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pandas as pd

from src.utils.exceptions import DataValidationError


def read_csv_chunks(
    path: Path,
    chunksize: int = 100_000,
    usecols: list[str] | None = None,
    dtype: dict[str, str] | None = None,
) -> Iterator[pd.DataFrame]:
    """Yield DataFrame chunks from a CSV file."""
    if not path.exists():
        raise DataValidationError(f"File not found: {path}")

    return pd.read_csv(
        path,
        chunksize=chunksize,
        usecols=usecols,
        dtype=dtype,
        low_memory=False,
    )


def read_csv_head(path: Path, nrows: int = 5) -> pd.DataFrame:
    """Read first N rows for schema inspection."""
    return pd.read_csv(path, nrows=nrows)


def count_csv_rows(path: Path, chunksize: int = 500_000) -> int:
    """Count total rows excluding header via chunked iteration."""
    total = 0
    for chunk in read_csv_chunks(path, chunksize=chunksize):
        total += len(chunk)
    return total


def load_full_table(
    path: Path,
    dtype: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Load entire CSV into memory (use only for small tables)."""
    return pd.read_csv(path, dtype=dtype, low_memory=False)
