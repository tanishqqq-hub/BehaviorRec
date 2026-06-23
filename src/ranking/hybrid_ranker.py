"""
Hybrid ranking engine — Phase 11.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from src.retrieval.candidate_generator import Candidate


@dataclass
class RankedItem:
    item_id: int
    final_score: float
    content_score: float = 0.0
    cf_score: float = 0.0
    popularity_score: float = 0.0
    affinity_score: float = 0.0
    behavioral_score: float = 0.0
    sources: list[str] = field(default_factory=list)


class HybridRanker:
    """Weighted score fusion across retrieval and user signals."""

    def __init__(
        self,
        weights: dict[str, float] | None = None,
    ) -> None:
        self.weights = weights or {
            "content": 0.25,
            "collaborative": 0.30,
            "popularity": 0.15,
            "user_affinity": 0.20,
            "behavioral": 0.10,
        }

    def _normalize_scores(self, candidates: list[Candidate]) -> list[Candidate]:
        for attr in ("content_score", "cf_score", "popularity_score"):
            values = [getattr(c, attr) for c in candidates]
            max_val = max(values) if values and max(values) > 0 else 1.0
            for c in candidates:
                setattr(c, attr, getattr(c, attr) / max_val)
        return candidates

    def _user_affinity(
        self,
        candidates: list[Candidate],
        user_top_category: int | None,
        items: pd.DataFrame,
    ) -> dict[int, float]:
        if user_top_category is None:
            return {c.item_id: 0.0 for c in candidates}

        item_cats = items.set_index("itemid")["categoryid"].to_dict()
        scores: dict[int, float] = {}
        for c in candidates:
            cat = item_cats.get(c.item_id)
            scores[c.item_id] = 1.0 if cat == user_top_category else 0.0
        return scores

    def _behavioral_score(self, candidates: list[Candidate]) -> dict[int, float]:
        return {
            c.item_id: min(1.0, c.cf_score + c.content_score)
            for c in candidates
        }

    def rank(
        self,
        candidates: list[Candidate],
        user_top_category: int | None = None,
        items: pd.DataFrame | None = None,
        top_k: int = 20,
    ) -> list[RankedItem]:
        if not candidates:
            return []

        candidates = self._normalize_scores(candidates)
        affinity = self._user_affinity(
            candidates, user_top_category, items if items is not None else pd.DataFrame()
        )
        behavioral = self._behavioral_score(candidates)

        ranked: list[RankedItem] = []
        for c in candidates:
            aff = affinity.get(c.item_id, 0.0)
            beh = behavioral.get(c.item_id, 0.0)
            final = (
                self.weights["content"] * c.content_score
                + self.weights["collaborative"] * c.cf_score
                + self.weights["popularity"] * c.popularity_score
                + self.weights["user_affinity"] * aff
                + self.weights["behavioral"] * beh
            )
            ranked.append(RankedItem(
                item_id=c.item_id,
                final_score=round(final, 6),
                content_score=c.content_score,
                cf_score=c.cf_score,
                popularity_score=c.popularity_score,
                affinity_score=aff,
                behavioral_score=beh,
                sources=c.sources,
            ))

        ranked.sort(key=lambda x: -x.final_score)
        return ranked[:top_k]
