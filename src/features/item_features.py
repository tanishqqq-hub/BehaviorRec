"""
Product/item feature engineering — Phase 5.
"""

from __future__ import annotations

import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def build_item_features(events: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    """Build per-item features: popularity, purchase frequency, category stats."""
    logger.info("Building item features...")

    features = (
        events.groupby("itemid", sort=False)
        .agg(
            interaction_count=("event", "count"),
            unique_users=("visitorid", "nunique"),
            total_weight=("event_weight", "sum"),
            first_event_ts=("timestamp", "min"),
            last_event_ts=("timestamp", "max"),
        )
        .reset_index()
        .rename(columns={"itemid": "item_id"})
    )

    event_counts = pd.crosstab(events["itemid"], events["event"])
    features = features.merge(
        event_counts.rename(columns={
            "view": "view_count",
            "addtocart": "addtocart_count",
            "transaction": "transaction_count",
        }),
        left_on="item_id",
        right_index=True,
        how="left",
    )
    for col in ("view_count", "addtocart_count", "transaction_count"):
        if col not in features.columns:
            features[col] = 0
        features[col] = features[col].fillna(0).astype("int32")

    features["conversion_rate"] = (
        features["transaction_count"] / features["interaction_count"].clip(lower=1)
    ).round(4)
    features["cart_rate"] = (
        features["addtocart_count"] / features["interaction_count"].clip(lower=1)
    ).round(4)

    catalog = items.rename(columns={"itemid": "item_id"})
    features = catalog.merge(features, on="item_id", how="left")
    features["interaction_count"] = features["interaction_count"].fillna(0).astype(int)
    features["has_events"] = features["has_events"].fillna(0).astype(int)

    logger.info("Item features built for %s items", f"{len(features):,}")
    return features
