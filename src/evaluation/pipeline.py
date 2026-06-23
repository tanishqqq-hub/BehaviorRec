"""
Evaluation pipeline — Phase 13.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import numpy as np

from src.config.config_manager import ConfigManager
from src.evaluation.metrics import EvaluationMetrics, evaluate_recommendations
from src.ranking.hybrid_ranker import HybridRanker
from src.retrieval.candidate_generator import CandidateGenerator
from src.retrieval.collaborative import ItemItemCFRetriever
from src.retrieval.content_based import ContentBasedRetriever
from src.retrieval.popularity import PopularityRetriever
from src.utils.logger import get_logger
from src.utils.paths import ProjectPaths

logger = get_logger(__name__)


@dataclass
class EvaluationReport:
    generated_at: str = ""
    metrics: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"generated_at": self.generated_at, "metrics": self.metrics}


class EvaluationPipeline:
    def __init__(self, config: ConfigManager) -> None:
        self.config = config
        self.paths = ProjectPaths.from_config(config)
        self.k_values = config.get("evaluation", "k_values", default=[5, 10, 20])

    def run(self, sample_users: int = 500) -> EvaluationReport:
        import pandas as pd

        report = EvaluationReport(generated_at=datetime.now(tz=timezone.utc).isoformat())
        model_dir = self.paths.data_models

        events = pd.read_parquet(self.paths.data_processed / "events.parquet")
        items = pd.read_parquet(self.paths.data_processed / "items.parquet")

        content = ContentBasedRetriever.load(model_dir / "content_retriever.joblib")
        cf = ItemItemCFRetriever.load(model_dir / "cf_retriever.joblib")
        pop = PopularityRetriever.load(model_dir / "popularity_retriever.joblib")
        generator = CandidateGenerator(content, cf, pop)
        ranker = HybridRanker(
            weights=self.config.get("recommendation", "ranking", "hybrid_weights", default={})
        )

        split_ts = events["timestamp"].quantile(0.8)
        train = events[events["timestamp"] <= split_ts]
        test = events[events["timestamp"] > split_ts]

        rng = np.random.default_rng(42)
        test_users = test["visitorid"].unique()
        if len(test_users) > sample_users:
            test_users = rng.choice(test_users, size=sample_users, replace=False)

        user_recs: dict[int, list[int]] = {}
        user_relevant: dict[int, set[int]] = {}

        item_cats = items.set_index("itemid")["categoryid"].dropna().astype(int).to_dict()

        for uid in test_users:
            uid = int(uid)
            train_items = train[train["visitorid"] == uid]["itemid"].tolist()
            test_items = test[
                (test["visitorid"] == uid) & (test["event"].isin(["addtocart", "transaction"]))
            ]["itemid"].tolist()

            if not test_items:
                continue

            user_relevant[uid] = set(test_items)
            user_feat = train[train["visitorid"] == uid]
            top_cat = None
            if not user_feat.empty:
                merged = user_feat.merge(items[["itemid", "categoryid"]], on="itemid")
                if not merged["categoryid"].dropna().empty:
                    top_cat = int(merged["categoryid"].mode().iloc[0])

            candidates = generator.generate(train_items)
            ranked = ranker.rank(candidates, user_top_category=top_cat, items=items, top_k=20)
            user_recs[uid] = [r.item_id for r in ranked]

        metrics = evaluate_recommendations(
            user_recs, user_relevant, item_cats, catalog_size=len(items), k_values=self.k_values
        )
        report.metrics = {
            "precision_at_k": metrics.precision_at_k,
            "recall_at_k": metrics.recall_at_k,
            "map_at_k": metrics.map_at_k,
            "ndcg_at_k": metrics.ndcg_at_k,
            "coverage": metrics.coverage,
            "diversity": metrics.diversity,
            "num_users_evaluated": metrics.num_users_evaluated,
        }

        out_path = self.paths.artifacts / "evaluation_report.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8") as handle:
            json.dump(report.to_dict(), handle, indent=2)

        logger.info("Evaluation complete: %s", report.metrics)
        return report
