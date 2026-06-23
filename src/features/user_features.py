"""
User feature engineering — Phase 5.

Vectorized implementation — avoids per-group Python lambdas on ~1.4M users.
"""

from __future__ import annotations

import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def build_user_features(events: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    """
    Build per-user features from cleaned events.

    Features: interaction counts, purchase rate, activity span, category affinity.
    """
    logger.info("Aggregating base user stats (%s events)...", f"{len(events):,}")

    features = (
        events.groupby("visitorid", sort=False)
        .agg(
            interaction_count=("event", "count"),
            total_weight=("event_weight", "sum"),
            unique_items=("itemid", "nunique"),
            first_event_ts=("timestamp", "min"),
            last_event_ts=("timestamp", "max"),
        )
        .reset_index()
        .rename(columns={"visitorid": "user_id"})
    )

    logger.info("Computing event-type counts (crosstab)...")
    event_counts = pd.crosstab(events["visitorid"], events["event"])
    features = features.merge(
        event_counts.rename(columns={
            "view": "view_count",
            "addtocart": "addtocart_count",
            "transaction": "transaction_count",
        }),
        left_on="user_id",
        right_index=True,
        how="left",
    )
    for col in ("view_count", "addtocart_count", "transaction_count"):
        if col not in features.columns:
            features[col] = 0
        features[col] = features[col].fillna(0).astype("int32")

    features["purchase_rate"] = (
        features["transaction_count"] / features["interaction_count"]
    ).round(4)
    features["avg_event_weight"] = (
        features["total_weight"] / features["interaction_count"]
    ).round(4)
    features["activity_span_days"] = (
        (features["last_event_ts"] - features["first_event_ts"]) / (1000 * 86400)
    ).round(2)

    logger.info("Computing top category per user...")
    item_cats = items[["itemid", "categoryid"]].dropna(subset=["categoryid"])
    event_cats = events[["visitorid", "itemid"]].merge(
        item_cats, on="itemid", how="inner"
    )
    cat_counts = (
        event_cats.groupby(["visitorid", "categoryid"], sort=False, observed=True)
        .size()
        .reset_index(name="cat_count")
    )
    top_idx = cat_counts.groupby("visitorid", sort=False)["cat_count"].idxmax()
    top_cat = (
        cat_counts.loc[top_idx]
        .rename(columns={
            "visitorid": "user_id",
            "categoryid": "top_category_id",
            "cat_count": "top_category_interactions",
        })
        [["user_id", "top_category_id", "top_category_interactions"]]
    )

    features = features.merge(top_cat, on="user_id", how="left")
    logger.info("User features built for %s users", f"{len(features):,}")
    return features
