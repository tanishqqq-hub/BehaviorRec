"""
Events data cleaning.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.data.loader import read_csv_chunks
from src.utils.constants import EVENT_TYPES, EVENT_WEIGHTS
from src.utils.logger import get_logger

logger = get_logger(__name__)


def clean_events(
    path: Path,
    remove_duplicates: bool = True,
    chunksize: int = 200_000,
) -> pd.DataFrame:
    """
    Clean events CSV: type casting, invalid row removal, deduplication.

    Returns cleaned DataFrame with added columns:
    - event_weight
    - event_datetime (UTC)
    """
    chunks: list[pd.DataFrame] = []

    for chunk in read_csv_chunks(path, chunksize=chunksize):
        chunk = chunk.copy()
        chunk = chunk[chunk["event"].isin(EVENT_TYPES)]
        chunk = chunk.dropna(subset=["timestamp", "visitorid", "event", "itemid"])
        chunk["timestamp"] = chunk["timestamp"].astype("int64")
        chunk["visitorid"] = chunk["visitorid"].astype("int64")
        chunk["itemid"] = chunk["itemid"].astype("int64")
        chunk["event"] = chunk["event"].astype(str)
        chunk = chunk[chunk["timestamp"] > 0]
        chunk = chunk[chunk["visitorid"] > 0]
        chunk = chunk[chunk["itemid"] > 0]

        if "transactionid" in chunk.columns:
            chunk["transactionid"] = chunk["transactionid"].astype("string")

        chunks.append(chunk)

    df = pd.concat(chunks, ignore_index=True)
    before = len(df)

    if remove_duplicates:
        df = df.drop_duplicates()

    df["event_weight"] = df["event"].map(EVENT_WEIGHTS).astype("float32")
    df["event_datetime"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df = df.sort_values("timestamp").reset_index(drop=True)

    logger.info(
        "Cleaned events: %s -> %s rows (removed %s)",
        f"{before:,}", f"{len(df):,}", f"{before - len(df):,}",
    )
    return df
