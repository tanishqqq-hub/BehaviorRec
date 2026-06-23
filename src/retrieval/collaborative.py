"""
Collaborative filtering retrieval — Phase 9.
"""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.metrics.pairwise import cosine_similarity

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ItemItemCFRetriever:
    """Item-item collaborative filtering on implicit feedback matrix."""

    def __init__(self, top_k: int = 200, max_items: int = 20_000) -> None:
        self.top_k = top_k
        self.max_items = max_items
        self.item_ids: np.ndarray | None = None
        self._item_to_idx: dict[int, int] = {}
        self._similar_items: dict[int, list[tuple[int, float]]] = {}

    def fit(self, events: pd.DataFrame) -> None:
        item_counts = events["itemid"].value_counts()
        top_items = item_counts.head(self.max_items).index.tolist()
        top_set = set(top_items)

        filtered = events[events["itemid"].isin(top_set)]
        agg = (
            filtered.groupby(["visitorid", "itemid"], sort=False)["event_weight"]
            .sum()
            .reset_index()
        )

        users = agg["visitorid"].unique()
        user_to_idx = {u: i for i, u in enumerate(users)}
        item_to_idx = {item: i for i, item in enumerate(top_items)}

        rows = agg["visitorid"].map(user_to_idx).values
        cols = agg["itemid"].map(item_to_idx).values
        data = agg["event_weight"].astype(np.float32).values

        matrix = csr_matrix(
            (data, (rows, cols)),
            shape=(len(users), len(top_items)),
            dtype=np.float32,
        )

        self.item_ids = np.array(top_items)
        self._item_to_idx = {int(iid): idx for idx, iid in enumerate(top_items)}

        item_matrix = matrix.T
        sim_matrix = cosine_similarity(item_matrix, dense_output=False)

        logger.info("Computing top similar items for %s items...", len(top_items))
        for idx, item_id in enumerate(top_items):
            sims = sim_matrix[idx].toarray().flatten()
            sims[idx] = 0.0
            top_indices = np.argpartition(sims, -min(self.top_k, len(sims) - 1))[-self.top_k:]
            top_indices = top_indices[np.argsort(sims[top_indices])[::-1]]
            self._similar_items[int(item_id)] = [
                (int(top_items[j]), float(sims[j]))
                for j in top_indices if sims[j] > 0
            ]

        logger.info("Item-item CF fitted on %s items", f"{len(top_items):,}")

    def retrieve(
        self,
        user_item_ids: list[int],
        exclude: set[int] | None = None,
    ) -> list[tuple[int, float]]:
        exclude = exclude or set()
        scores: dict[int, float] = {}

        for item_id in user_item_ids:
            for sim_item, score in self._similar_items.get(item_id, []):
                if sim_item in exclude or sim_item in user_item_ids:
                    continue
                scores[sim_item] = scores.get(sim_item, 0.0) + score

        return sorted(scores.items(), key=lambda x: -x[1])[: self.top_k]

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({
            "similar_items": self._similar_items,
            "item_ids": self.item_ids,
            "item_to_idx": self._item_to_idx,
            "top_k": self.top_k,
        }, path)

    @classmethod
    def load(cls, path: Path) -> ItemItemCFRetriever:
        data = joblib.load(path)
        retriever = cls(top_k=data["top_k"])
        retriever._similar_items = data["similar_items"]
        retriever.item_ids = data["item_ids"]
        retriever._item_to_idx = data["item_to_idx"]
        return retriever
