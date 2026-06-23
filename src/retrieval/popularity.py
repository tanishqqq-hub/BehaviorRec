"""
Popularity-based retrieval with time decay — Phase 8/10.
"""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PopularityRetriever:
    """Time-decayed popularity retrieval."""

    def __init__(self, top_k: int = 100, half_life_days: float = 7.0) -> None:
        self.top_k = top_k
        self.half_life_days = half_life_days
        self._popularity: dict[int, float] = {}

    def fit(self, events: pd.DataFrame) -> None:
        max_ts = int(events["timestamp"].max())
        decay_lambda = np.log(2) / (self.half_life_days * 86400 * 1000)
        age_ms = max_ts - events["timestamp"].astype(np.int64)
        decayed = events["event_weight"] * np.exp(-decay_lambda * age_ms)

        scores = (
            pd.DataFrame({"itemid": events["itemid"], "score": decayed})
            .groupby("itemid", sort=False)["score"]
            .sum()
        )
        self._popularity = {int(k): float(v) for k, v in scores.items()}
        logger.info("Popularity retriever fitted on %s items", f"{len(self._popularity):,}")

    def retrieve(self, exclude: set[int] | None = None) -> list[tuple[int, float]]:
        exclude = exclude or set()
        ranked = [
            (iid, score)
            for iid, score in self._popularity.items()
            if iid not in exclude
        ]
        ranked.sort(key=lambda x: -x[1])
        return ranked[: self.top_k]

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({
            "popularity": self._popularity,
            "top_k": self.top_k,
            "half_life_days": self.half_life_days,
        }, path)

    @classmethod
    def load(cls, path: Path) -> PopularityRetriever:
        data = joblib.load(path)
        retriever = cls(top_k=data["top_k"], half_life_days=data["half_life_days"])
        retriever._popularity = data["popularity"]
        return retriever
