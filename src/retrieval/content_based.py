"""
Content-based retrieval using TF-IDF — Phase 8.
"""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ContentBasedRetriever:
    """TF-IDF product retrieval with cosine similarity."""

    def __init__(self, top_k: int = 200) -> None:
        self.top_k = top_k
        self.vectorizer: TfidfVectorizer | None = None
        self.tfidf_matrix = None
        self.item_ids: np.ndarray | None = None
        self._item_to_idx: dict[int, int] = {}

    def fit(self, item_properties: pd.DataFrame, items: pd.DataFrame) -> None:
        """Build TF-IDF vectors from item property text."""
        item_properties = item_properties.copy()
        item_properties["token"] = (
            item_properties["property"].astype(str) + " " + item_properties["value"].astype(str)
        )
        docs = (
            item_properties.groupby("itemid", sort=False)["token"]
            .agg(" ".join)
            .reset_index(name="document")
        )
        docs = docs.merge(items[["itemid"]], on="itemid", how="inner")

        self.item_ids = docs["itemid"].values
        self._item_to_idx = {int(iid): idx for idx, iid in enumerate(self.item_ids)}

        self.vectorizer = TfidfVectorizer(max_features=5000, stop_words="english")
        self.tfidf_matrix = self.vectorizer.fit_transform(docs["document"])
        logger.info("Content-based retriever fitted on %s items", f"{len(self.item_ids):,}")

    def retrieve(self, seed_item_ids: list[int], exclude: set[int] | None = None) -> list[tuple[int, float]]:
        """Retrieve similar items to seed items."""
        if self.tfidf_matrix is None or self.item_ids is None:
            return []

        exclude = exclude or set()
        scores: dict[int, float] = {}

        for seed in seed_item_ids:
            idx = self._item_to_idx.get(seed)
            if idx is None:
                continue
            sims = cosine_similarity(self.tfidf_matrix[idx], self.tfidf_matrix).flatten()
            for i, score in enumerate(sims):
                iid = int(self.item_ids[i])
                if iid in exclude or iid == seed:
                    continue
                scores[iid] = max(scores.get(iid, 0.0), float(score))

        ranked = sorted(scores.items(), key=lambda x: -x[1])[: self.top_k]
        return ranked

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({
            "vectorizer": self.vectorizer,
            "tfidf_matrix": self.tfidf_matrix,
            "item_ids": self.item_ids,
            "item_to_idx": self._item_to_idx,
            "top_k": self.top_k,
        }, path)

    @classmethod
    def load(cls, path: Path) -> ContentBasedRetriever:
        data = joblib.load(path)
        retriever = cls(top_k=data["top_k"])
        retriever.vectorizer = data["vectorizer"]
        retriever.tfidf_matrix = data["tfidf_matrix"]
        retriever.item_ids = data["item_ids"]
        retriever._item_to_idx = data["item_to_idx"]
        return retriever
