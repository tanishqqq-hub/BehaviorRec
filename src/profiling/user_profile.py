"""
User profiling — Phase 7 (vectorized).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class UserProfile:
    user_id: int
    interaction_count: int = 0
    top_categories: dict[int, float] = field(default_factory=dict)
    preferred_event: str = "view"
    activity_level: str = "low"
    interests: list[str] = field(default_factory=list)


def _activity_level_series(counts: pd.Series) -> pd.Series:
    return pd.Series(
        np.select(
            [counts >= 10, counts >= 3],
            ["high", "medium"],
            default="low",
        ),
        index=counts.index,
    )


def build_user_profile(
    user_id: int,
    user_features: pd.Series,
    events: pd.DataFrame,
    items: pd.DataFrame,
) -> UserProfile:
    """Single-user profile (used by live API)."""
    user_events = events[events["visitorid"] == user_id]
    merged = user_events.merge(items[["itemid", "categoryid"]], on="itemid", how="left")

    cat_dist: dict[int, float] = {}
    if not merged.empty and merged["categoryid"].notna().any():
        counts = merged["categoryid"].value_counts(normalize=True)
        cat_dist = {int(k): round(float(v), 4) for k, v in counts.head(5).items()}

    event_dist = user_events["event"].value_counts()
    preferred = str(event_dist.index[0]) if not event_dist.empty else "view"
    count = int(user_features.get("interaction_count", 0))

    level = "high" if count >= 10 else "medium" if count >= 3 else "low"
    return UserProfile(
        user_id=user_id,
        interaction_count=count,
        top_categories=cat_dist,
        preferred_event=preferred,
        activity_level=level,
        interests=[f"category_{c}" for c in cat_dist],
    )


def build_all_profiles(
    user_features: pd.DataFrame,
    events: pd.DataFrame | None = None,
    items: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Build profiles for all users from precomputed features — vectorized."""
    logger.info("Building user profiles for %s users...", f"{len(user_features):,}")
    df = user_features.copy()

    df["preferred_event"] = "view"
    if events is not None and not events.empty:
        logger.info("Computing preferred event per user (crosstab)...")
        event_tab = pd.crosstab(events["visitorid"], events["event"])
        priority = ["transaction", "addtocart", "view"]
        pref = pd.Series("view", index=event_tab.index, name="preferred_event")
        for evt in priority:
            if evt in event_tab.columns:
                pref[event_tab[evt] > 0] = evt
        df = df.merge(
            pref.reset_index().rename(columns={"visitorid": "user_id"}),
            on="user_id",
            how="left",
        )
        df["preferred_event"] = df["preferred_event_y"].fillna(df["preferred_event_x"])
        df.drop(columns=["preferred_event_x", "preferred_event_y"], inplace=True, errors="ignore")

    df["activity_level"] = _activity_level_series(df["interaction_count"])

    df["top_categories"] = "{}"
    df["interests"] = ""
    if "top_category_id" in df.columns:
        has_cat = df["top_category_id"].notna()
        cid = df.loc[has_cat, "top_category_id"].astype(int).astype(str)
        df.loc[has_cat, "top_categories"] = "{" + cid + ": 1.0}"
        df.loc[has_cat, "interests"] = "category_" + cid

    logger.info("User profiles complete.")
    return df[[
        "user_id", "interaction_count", "top_categories",
        "preferred_event", "activity_level", "interests",
    ]]
