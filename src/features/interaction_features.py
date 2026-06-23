"""
Interaction-level feature engineering — Phase 5.
"""

from __future__ import annotations

import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def build_interaction_features(events: pd.DataFrame) -> pd.DataFrame:
    """Build interaction features using vectorized group transforms only."""
    logger.info("Building interaction features (%s rows)...", f"{len(events):,}")

    cols = ["timestamp", "visitorid", "event", "itemid", "event_weight", "event_datetime"]
    df = events[cols].copy()

    user_sorted = df.sort_values(["visitorid", "timestamp"], kind="mergesort")
    ug = user_sorted.groupby("visitorid", sort=False)
    user_sorted["user_event_rank"] = ug.cumcount() + 1
    user_sorted["user_cumulative_events"] = user_sorted["user_event_rank"]
    user_first = ug["timestamp"].transform("min")
    user_sorted["hours_since_user_first"] = (
        (user_sorted["timestamp"] - user_first) / 3_600_000
    ).round(2)

    item_sorted = df.sort_values(["itemid", "timestamp"], kind="mergesort")
    ig = item_sorted.groupby("itemid", sort=False)
    item_ranks = ig.cumcount() + 1
    item_first = ig["timestamp"].transform("min")
    item_hours = ((item_sorted["timestamp"] - item_first) / 3_600_000).round(2)

    user_sorted["item_event_rank"] = 0
    user_sorted["hours_since_item_first"] = 0.0
    user_sorted.loc[item_sorted.index, "item_event_rank"] = item_ranks.values
    user_sorted.loc[item_sorted.index, "hours_since_item_first"] = item_hours.values

    logger.info("Interaction features complete.")
    return user_sorted
