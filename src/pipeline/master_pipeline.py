"""
Master training pipeline — runs phases 3-13.
"""

from __future__ import annotations

from src.config.config_manager import ConfigManager
from src.data.cleaning.pipeline import DataCleaningPipeline
from src.data.eda.analyzer import EDAAnalyzer
from src.evaluation.pipeline import EvaluationPipeline
from src.features.pipeline import FeatureEngineeringPipeline
from src.profiling.pipeline import ProfilingPipeline
from src.ranking.pipeline import RankingTrainingPipeline
from src.retrieval.pipeline import RetrievalTrainingPipeline
from src.utils.dataset_gate import DatasetGate
from src.utils.logger import configure_root_logging, get_logger

logger = get_logger(__name__)


class MasterPipeline:
    """Orchestrate full offline training pipeline."""

    def __init__(self, config: ConfigManager | None = None) -> None:
        self.config = config or ConfigManager()

    def run(
        self,
        skip_cleaning: bool = False,
        skip_eda: bool = False,
        skip_evaluation: bool = False,
    ) -> None:
        DatasetGate(self.config).assert_ready()
        configure_root_logging(self.config.get("logging", default={}))

        if not skip_cleaning:
            logger.info("=== Phase 3: Data Cleaning ===")
            DataCleaningPipeline(self.config).run()

        if not skip_eda:
            logger.info("=== Phase 4: EDA ===")
            EDAAnalyzer(self.config).run()

        logger.info("=== Phase 5: Feature Engineering ===")
        FeatureEngineeringPipeline(self.config).run()

        logger.info("=== Phases 6-7: Profiling ===")
        ProfilingPipeline(self.config).run()

        logger.info("=== Phases 8-10: Retrieval Training ===")
        RetrievalTrainingPipeline(self.config).run()

        logger.info("=== Phases 11-12: Ranking Training ===")
        RankingTrainingPipeline(self.config).run()

        if not skip_evaluation:
            logger.info("=== Phase 13: Evaluation ===")
            EvaluationPipeline(self.config).run()

        logger.info("=== Master pipeline complete ===")
