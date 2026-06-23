"""
Retrieval model training pipeline — Phases 8-10.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from src.config.config_manager import ConfigManager
from src.retrieval.collaborative import ItemItemCFRetriever
from src.retrieval.content_based import ContentBasedRetriever
from src.retrieval.popularity import PopularityRetriever
from src.utils.logger import get_logger
from src.utils.paths import ProjectPaths

logger = get_logger(__name__)


@dataclass
class RetrievalReport:
    generated_at: str = ""
    model_paths: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"generated_at": self.generated_at, "model_paths": self.model_paths}


class RetrievalTrainingPipeline:
    def __init__(self, config: ConfigManager) -> None:
        self.config = config
        self.paths = ProjectPaths.from_config(config)
        rec_cfg = config.get("recommendation", default={})
        retrieval_cfg = rec_cfg.get("retrieval", {})

        self.content = ContentBasedRetriever(
            top_k=retrieval_cfg.get("content_based", {}).get("top_k", 200)
        )
        self.cf = ItemItemCFRetriever(
            top_k=retrieval_cfg.get("collaborative_filtering", {}).get("top_k", 200),
            max_items=5000,
        )
        self.popularity = PopularityRetriever(
            top_k=retrieval_cfg.get("popularity", {}).get("top_k", 100),
            half_life_days=retrieval_cfg.get("popularity", {}).get("decay_half_life_days", 7),
        )

    def run(self) -> RetrievalReport:
        import pandas as pd

        report = RetrievalReport(generated_at=datetime.now(tz=timezone.utc).isoformat())
        model_dir = self.paths.data_models
        model_dir.mkdir(parents=True, exist_ok=True)

        events = pd.read_parquet(self.paths.data_processed / "events.parquet")
        items = pd.read_parquet(self.paths.data_processed / "items.parquet")
        props = pd.read_parquet(self.paths.data_processed / "item_properties.parquet")

        logger.info("Training content-based retriever...")
        self.content.fit(props, items)
        content_path = model_dir / "content_retriever.joblib"
        self.content.save(content_path)
        report.model_paths["content"] = str(content_path)

        logger.info("Training item-item CF retriever...")
        self.cf.fit(events)
        cf_path = model_dir / "cf_retriever.joblib"
        self.cf.save(cf_path)
        report.model_paths["collaborative"] = str(cf_path)

        logger.info("Training popularity retriever...")
        self.popularity.fit(events)
        pop_path = model_dir / "popularity_retriever.joblib"
        self.popularity.save(pop_path)
        report.model_paths["popularity"] = str(pop_path)

        report_path = model_dir / "retrieval_report.json"
        with report_path.open("w", encoding="utf-8") as handle:
            json.dump(report.to_dict(), handle, indent=2)

        logger.info("Retrieval training complete.")
        return report
