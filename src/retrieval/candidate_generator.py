"""
Unified candidate generation — Phase 10.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.retrieval.collaborative import ItemItemCFRetriever
from src.retrieval.content_based import ContentBasedRetriever
from src.retrieval.popularity import PopularityRetriever


@dataclass
class Candidate:
    item_id: int
    content_score: float = 0.0
    cf_score: float = 0.0
    popularity_score: float = 0.0
    sources: list[str] = field(default_factory=list)


class CandidateGenerator:
    """Merge candidates from multiple retrieval strategies."""

    def __init__(
        self,
        content: ContentBasedRetriever,
        cf: ItemItemCFRetriever,
        popularity: PopularityRetriever,
        pool_size: int = 500,
    ) -> None:
        self.content = content
        self.cf = cf
        self.popularity = popularity
        self.pool_size = pool_size

    def generate(
        self,
        user_item_ids: list[int],
        exclude: set[int] | None = None,
    ) -> list[Candidate]:
        exclude = exclude or set()
        exclude.update(user_item_ids)
        pool: dict[int, Candidate] = {}

        def _add(items: list[tuple[int, float]], source: str, score_field: str) -> None:
            for item_id, score in items:
                if item_id not in pool:
                    pool[item_id] = Candidate(item_id=item_id)
                c = pool[item_id]
                setattr(c, score_field, max(getattr(c, score_field), score))
                if source not in c.sources:
                    c.sources.append(source)

        seed_items = user_item_ids[-5:] if user_item_ids else []
        _add(self.content.retrieve(seed_items, exclude=exclude), "content", "content_score")
        _add(self.cf.retrieve(user_item_ids, exclude=exclude), "collaborative", "cf_score")
        _add(self.popularity.retrieve(exclude=exclude), "popularity", "popularity_score")

        candidates = list(pool.values())
        candidates.sort(
            key=lambda c: c.content_score + c.cf_score + c.popularity_score,
            reverse=True,
        )
        return candidates[: self.pool_size]
