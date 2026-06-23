"""
End-to-end recommendation engine — Phase 14.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from src.config.config_manager import ConfigManager
from src.profiling.search_intent import SearchIntent, simulate_search_intent
from src.profiling.user_profile import UserProfile, build_user_profile
from src.ranking.hybrid_ranker import HybridRanker, RankedItem
from src.retrieval.candidate_generator import Candidate, CandidateGenerator
from src.retrieval.collaborative import ItemItemCFRetriever
from src.retrieval.content_based import ContentBasedRetriever
from src.retrieval.popularity import PopularityRetriever
from src.utils.logger import get_logger
from src.utils.paths import ProjectPaths

logger = get_logger(__name__)


@dataclass
class RecommendationResult:
    user_id: int
    query: str | None
    intent: SearchIntent | None
    profile: UserProfile | None
    candidates: list[Candidate] = field(default_factory=list)
    recommendations: list[RankedItem] = field(default_factory=list)


class RecommendationEngine:
    """Production recommendation engine: retrieval → ranking → recommend."""

    def __init__(self, config: ConfigManager) -> None:
        self.config = config
        self.paths = ProjectPaths.from_config(config)
        self.model_dir = self.paths.data_models
        self._loaded = False

        self.events: pd.DataFrame | None = None
        self.items: pd.DataFrame | None = None
        self.categories: pd.DataFrame | None = None
        self.user_features: pd.DataFrame | None = None
        self.generator: CandidateGenerator | None = None
        self.ranker = HybridRanker(
            weights=config.get("recommendation", "ranking", "hybrid_weights", default={})
        )
        self.default_top_k = config.get("recommendation", "default_top_k", default=20)

    def load(self) -> None:
        if self._loaded:
            return

        logger.info("Loading recommendation engine artifacts...")
        self.events = pd.read_parquet(self.paths.data_processed / "events.parquet")
        self.items = pd.read_parquet(self.paths.data_processed / "items.parquet")
        self.categories = pd.read_parquet(self.paths.data_processed / "category_tree.parquet")

        feat_path = self.paths.data_features / "user_features.parquet"
        if feat_path.exists():
            self.user_features = pd.read_parquet(feat_path)

        content = ContentBasedRetriever.load(self.model_dir / "content_retriever.joblib")
        cf = ItemItemCFRetriever.load(self.model_dir / "cf_retriever.joblib")
        pop = PopularityRetriever.load(self.model_dir / "popularity_retriever.joblib")
        pool_size = self.config.get("recommendation", "candidate_pool_size", default=500)
        self.generator = CandidateGenerator(content, cf, pop, pool_size=pool_size)
        self._loaded = True
        logger.info("Recommendation engine ready.")

    def recommend(
        self,
        user_id: int,
        query: str | None = None,
        top_k: int | None = None,
    ) -> RecommendationResult:
        self.load()
        assert self.events is not None and self.items is not None
        assert self.categories is not None and self.generator is not None

        top_k = top_k or self.default_top_k
        user_events = self.events[self.events["visitorid"] == user_id]

        user_feat_row = None
        if self.user_features is not None:
            matches = self.user_features[self.user_features["user_id"] == user_id]
            if not matches.empty:
                user_feat_row = matches.iloc[0]

        profile = None
        if user_feat_row is not None:
            profile = build_user_profile(user_id, user_feat_row, user_events, self.items)
        elif not user_events.empty:
            import pandas as pd

            stub = pd.Series({"interaction_count": len(user_events)})
            profile = build_user_profile(user_id, stub, user_events, self.items)

        intent = simulate_search_intent(user_id, user_events, self.items, self.categories)
        if query:
            intent.query = query

        user_items = user_events["itemid"].tolist()
        top_cat = intent.predicted_category_id

        candidates = self.generator.generate(user_items)
        recommendations = self.ranker.rank(
            candidates, user_top_category=top_cat, items=self.items, top_k=top_k
        )

        return RecommendationResult(
            user_id=user_id,
            query=intent.query,
            intent=intent,
            profile=profile,
            candidates=candidates[:50],
            recommendations=recommendations,
        )

    @classmethod
    def from_config(cls, config: ConfigManager | None = None) -> RecommendationEngine:
        cfg = config or ConfigManager()
        engine = cls(cfg)
        engine.load()
        return engine
