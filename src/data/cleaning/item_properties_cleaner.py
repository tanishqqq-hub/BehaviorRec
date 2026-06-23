"""
Item properties cleaning and items master table construction.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.data.loader import read_csv_chunks
from src.utils.logger import get_logger

logger = get_logger(__name__)


def clean_item_properties(
    paths: list[Path],
    dedup_strategy: str = "latest_timestamp",
    chunksize: int = 500_000,
) -> pd.DataFrame:
    """
    Clean and merge item properties from part1 and part2.

    dedup_strategy:
    - latest_timestamp: keep most recent value per (itemid, property)
    - exact: remove only exact duplicate rows
    """
    chunks: list[pd.DataFrame] = []

    for path in paths:
        for chunk in read_csv_chunks(
            path,
            chunksize=chunksize,
            dtype={"timestamp": "int64", "itemid": "int64", "property": "str", "value": "str"},
        ):
            chunk = chunk.dropna(subset=["timestamp", "itemid", "property", "value"])
            chunk = chunk[chunk["itemid"] > 0]
            chunks.append(chunk)

    df = pd.concat(chunks, ignore_index=True)
    before = len(df)
    df = df.drop_duplicates()

    if dedup_strategy == "latest_timestamp":
        df = (
            df.sort_values("timestamp")
            .drop_duplicates(subset=["itemid", "property"], keep="last")
            .reset_index(drop=True)
        )
    elif dedup_strategy != "exact":
        raise ValueError(f"Unknown dedup_strategy: {dedup_strategy}")

    logger.info(
        "Cleaned item properties: %s -> %s rows",
        f"{before:,}", f"{len(df):,}",
    )
    return df


def build_items_master(
    properties_df: pd.DataFrame,
    event_item_ids: set[int] | None = None,
) -> pd.DataFrame:
    """
    Build denormalized items table from cleaned EAV properties.

    Extracts categoryid and available; flags items with events.
    """
    category_df = (
        properties_df[properties_df["property"] == "categoryid"][["itemid", "value"]]
        .rename(columns={"value": "categoryid"})
        .drop_duplicates("itemid", keep="last")
    )
    category_df["categoryid"] = pd.to_numeric(category_df["categoryid"], errors="coerce").astype("Int64")

    avail_df = (
        properties_df[properties_df["property"] == "available"][["itemid", "value"]]
        .rename(columns={"value": "available"})
        .drop_duplicates("itemid", keep="last")
    )
    avail_df["available"] = pd.to_numeric(avail_df["available"], errors="coerce").fillna(0).astype("int8")

    prop_counts = (
        properties_df.groupby("itemid")["property"]
        .nunique()
        .reset_index(name="property_count")
    )

    items = prop_counts.merge(category_df, on="itemid", how="left")
    items = items.merge(avail_df, on="itemid", how="left")
    items["available"] = items["available"].fillna(0).astype("int8")

    if event_item_ids is not None:
        items["has_events"] = items["itemid"].isin(event_item_ids).astype("int8")
    else:
        items["has_events"] = 0

    logger.info("Built items master: %s items", f"{len(items):,}")
    return items
