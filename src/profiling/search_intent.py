"""
Search intent simulation — Phase 6 (vectorized batch build).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class SearchIntent:
    user_id: int
    query: str
    predicted_category_id: int | None
    intent_type: str
    confidence: float


def _build_parent_map(category_tree: pd.DataFrame) -> dict[int, int | None]:
    parent_map: dict[int, int | None] = {}
    for cat_id, parent in zip(
        category_tree["categoryid"],
        category_tree["parentid"],
        strict=False,
    ):
        parent_map[int(cat_id)] = int(parent) if pd.notna(parent) else None
    return parent_map


def _category_path_query(category_id: int, parent_map: dict[int, int | None], max_len: int = 64) -> str:
    path_parts: list[str] = []
    current: int | None = category_id
    visited: set[int] = set()
    while current is not None and current not in visited:
        visited.add(current)
        path_parts.append(f"category_{current}")
        parent = parent_map.get(current)
        current = parent
    return " > ".join(reversed(path_parts))[:max_len]


def _build_query_lookup(
    category_ids: pd.Series,
    parent_map: dict[int, int | None],
    max_query_length: int = 64,
) -> dict[int, str]:
    unique_cats = category_ids.dropna().astype(int).unique()
    return {
        int(cat): _category_path_query(int(cat), parent_map, max_query_length)
        for cat in unique_cats
    }


def simulate_search_intent(
    user_id: int,
    user_events: pd.DataFrame,
    items: pd.DataFrame,
    category_tree: pd.DataFrame,
    max_query_length: int = 64,
) -> SearchIntent:
    """Single-user intent (used by live API)."""
    if user_events.empty:
        return SearchIntent(user_id, "popular products", None, "browse", 0.1)

    merged = user_events.merge(items[["itemid", "categoryid"]], on="itemid", how="left")
    merged = merged.dropna(subset=["categoryid"])
    if merged.empty:
        return SearchIntent(user_id, "recommended items", None, "browse", 0.2)

    cat_counts = merged["categoryid"].value_counts()
    top_cat = int(cat_counts.index[0])
    top_count = int(cat_counts.iloc[0])
    confidence = round(min(1.0, top_count / max(len(merged), 1) + 0.1), 3)

    parent_map = _build_parent_map(category_tree)
    query = _category_path_query(top_cat, parent_map, max_query_length)

    if (merged["event"] == "transaction").any():
        intent_type = "purchase"
    elif (merged["event"] == "addtocart").any():
        intent_type = "cart"
    else:
        intent_type = "browse"

    return SearchIntent(user_id, query, top_cat, intent_type, confidence)


def build_intent_dataset(
    events: pd.DataFrame,
    items: pd.DataFrame,
    category_tree: pd.DataFrame,
    user_features: pd.DataFrame | None = None,
    sample_users: int | None = None,
    max_query_length: int = 64,
) -> pd.DataFrame:
    """
    Build intent dataset for all users — fully vectorized, no per-user event scans.

    Uses user_features.top_category_id when available to avoid recomputation.
    """
    logger.info("Building search intents (vectorized)...")

    if user_features is not None:
        base = user_features[["user_id", "top_category_id", "interaction_count"]].copy()
    else:
        base = (
            events.groupby("visitorid", sort=False)
            .size()
            .reset_index(name="interaction_count")
            .rename(columns={"visitorid": "user_id"})
        )

    if sample_users and len(base) > sample_users:
        base = base.sample(n=sample_users, random_state=42)

    user_ids = base["user_id"].values
    events_sub = events[events["visitorid"].isin(user_ids)]

    logger.info("Computing intent types (crosstab)...")
    event_tab = pd.crosstab(events_sub["visitorid"], events_sub["event"])
    intent = pd.Series("browse", index=event_tab.index, name="intent_type")
    if "addtocart" in event_tab.columns:
        intent[event_tab["addtocart"] > 0] = "cart"
    if "transaction" in event_tab.columns:
        intent[event_tab["transaction"] > 0] = "purchase"

    intents = base.merge(
        intent.reset_index().rename(columns={"visitorid": "user_id"}),
        on="user_id",
        how="left",
    )
    intents["intent_type"] = intents["intent_type"].fillna("browse")

    if "top_category_id" not in intents.columns or intents["top_category_id"].isna().all():
        logger.info("Deriving top categories from events...")
        event_cats = events_sub[["visitorid", "itemid"]].merge(
            items[["itemid", "categoryid"]].dropna(),
            on="itemid",
            how="inner",
        )
        cat_counts = (
            event_cats.groupby(["visitorid", "categoryid"], sort=False, observed=True)
            .size()
            .reset_index(name="cat_count")
        )
        top_idx = cat_counts.groupby("visitorid", sort=False)["cat_count"].idxmax()
        top_cat = cat_counts.loc[top_idx].rename(columns={
            "visitorid": "user_id",
            "categoryid": "top_category_id",
            "cat_count": "top_category_interactions",
        })
        intents = intents.drop(columns=["top_category_id"], errors="ignore").merge(
            top_cat[["user_id", "top_category_id", "top_category_interactions"]],
            on="user_id",
            how="left",
        )
    else:
        if "top_category_interactions" not in intents.columns:
            intents["top_category_interactions"] = intents["interaction_count"]

    intents["confidence"] = (
        intents["top_category_interactions"].fillna(1)
        / intents["interaction_count"].clip(lower=1)
    ).clip(upper=1.0).round(3)

    logger.info("Building category path queries...")
    parent_map = _build_parent_map(category_tree)
    query_lookup = _build_query_lookup(
        intents["top_category_id"].dropna(), parent_map, max_query_length
    )
    intents["query"] = intents["top_category_id"].map(query_lookup)
    intents["query"] = intents["query"].fillna("recommended items")

    result = intents.rename(columns={"top_category_id": "predicted_category_id"})[
        ["user_id", "query", "predicted_category_id", "intent_type", "confidence"]
    ]
    logger.info("Built intent dataset for %s users", f"{len(result):,}")
    return result
