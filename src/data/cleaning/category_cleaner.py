"""
Category tree cleaning.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def clean_category_tree(path: Path) -> pd.DataFrame:
    """
    Clean category tree: deduplicate, normalize parentid, add hierarchy flags.
    """
    df = pd.read_csv(path, dtype={"categoryid": "int64"})
    before = len(df)

    df = df.drop_duplicates(subset=["categoryid"], keep="first")
    df["parentid"] = pd.to_numeric(df["parentid"], errors="coerce").astype("Int64")

    cat_ids = set(df["categoryid"].tolist())
    orphan_mask = df["parentid"].notna() & ~df["parentid"].isin(cat_ids)
    orphan_count = int(orphan_mask.sum())
    if orphan_count > 0:
        df.loc[orphan_mask, "parentid"] = pd.NA
        logger.warning("Nullified %s orphan parent references", orphan_count)

    df["is_root"] = df["parentid"].isna()
    children = set(df["parentid"].dropna().astype(int).tolist())
    df["is_leaf"] = ~df["categoryid"].isin(children)

    logger.info("Cleaned category tree: %s -> %s rows", before, len(df))
    return df
