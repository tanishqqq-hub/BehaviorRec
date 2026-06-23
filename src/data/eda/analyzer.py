"""
Exploratory Data Analysis — Phase 4.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.config.config_manager import ConfigManager
from src.utils.logger import get_logger
from src.utils.paths import ProjectPaths

logger = get_logger(__name__)
sns.set_theme(style="whitegrid", palette="muted")


@dataclass
class EDAReport:
    generated_at: str = ""
    metrics: dict[str, Any] = field(default_factory=dict)
    chart_paths: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "generated_at": self.generated_at,
            "metrics": self.metrics,
            "chart_paths": self.chart_paths,
        }


class EDAAnalyzer:
    """Generate EDA metrics and visualizations from processed data."""

    def __init__(self, config: ConfigManager) -> None:
        self.config = config
        self.paths = ProjectPaths.from_config(config)
        self.output_dir = self.paths.artifacts / "eda"

    def run(self) -> EDAReport:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        report = EDAReport(generated_at=datetime.now(tz=timezone.utc).isoformat())

        events = pd.read_parquet(self.paths.data_processed / "events.parquet")
        items = pd.read_parquet(self.paths.data_processed / "items.parquet")
        categories = pd.read_parquet(self.paths.data_processed / "category_tree.parquet")

        report.metrics = self._compute_metrics(events, items, categories)
        report.chart_paths = self._generate_charts(events, items, categories)

        report_path = self.output_dir / "eda_report.json"
        with report_path.open("w", encoding="utf-8") as handle:
            json.dump(report.to_dict(), handle, indent=2, default=str)

        logger.info("EDA complete. Charts: %s", len(report.chart_paths))
        return report

    def _compute_metrics(
        self,
        events: pd.DataFrame,
        items: pd.DataFrame,
        categories: pd.DataFrame,
    ) -> dict[str, Any]:
        user_counts = events.groupby("visitorid").size()
        item_counts = events.groupby("itemid").size()

        return {
            "events": {
                "total": len(events),
                "unique_users": events["visitorid"].nunique(),
                "unique_items": events["itemid"].nunique(),
                "event_distribution": events["event"].value_counts().to_dict(),
                "date_min": str(events["event_datetime"].min()),
                "date_max": str(events["event_datetime"].max()),
            },
            "users": {
                "mean_interactions": round(float(user_counts.mean()), 2),
                "median_interactions": round(float(user_counts.median()), 2),
                "p95_interactions": round(float(user_counts.quantile(0.95)), 2),
                "max_interactions": int(user_counts.max()),
            },
            "items": {
                "catalog_size": len(items),
                "items_with_events": int(items["has_events"].sum()),
                "items_without_events": int((items["has_events"] == 0).sum()),
                "available_pct": round(100.0 * items["available"].mean(), 2),
                "mean_interactions": round(float(item_counts.mean()), 2),
                "median_interactions": round(float(item_counts.median()), 2),
            },
            "categories": {
                "total": len(categories),
                "root_categories": int(categories["is_root"].sum()),
                "leaf_categories": int(categories["is_leaf"].sum()),
            },
            "sparsity": {
                "matrix_density": round(
                    len(events) / (events["visitorid"].nunique() * events["itemid"].nunique()),
                    8,
                ),
            },
        }

    def _generate_charts(
        self,
        events: pd.DataFrame,
        items: pd.DataFrame,
        categories: pd.DataFrame,
    ) -> list[str]:
        paths: list[str] = []

        # Event distribution
        fig, ax = plt.subplots(figsize=(8, 5))
        events["event"].value_counts().plot(kind="bar", ax=ax, color=["#4C72B0", "#55A868", "#C44E52"])
        ax.set_title("Event Type Distribution")
        ax.set_xlabel("Event")
        ax.set_ylabel("Count")
        p = self.output_dir / "event_distribution.png"
        fig.tight_layout()
        fig.savefig(p, dpi=120)
        plt.close(fig)
        paths.append(str(p))

        # Daily activity
        daily = events.groupby(events["event_datetime"].dt.date).size()
        fig, ax = plt.subplots(figsize=(12, 4))
        daily.plot(ax=ax, color="#4C72B0")
        ax.set_title("Daily Event Volume")
        ax.set_xlabel("Date")
        ax.set_ylabel("Events")
        p = self.output_dir / "daily_activity.png"
        fig.tight_layout()
        fig.savefig(p, dpi=120)
        plt.close(fig)
        paths.append(str(p))

        # User interaction distribution (log scale)
        user_counts = events.groupby("visitorid").size()
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(user_counts, bins=50, color="#4C72B0", edgecolor="white")
        ax.set_yscale("log")
        ax.set_title("User Interaction Distribution (log scale)")
        ax.set_xlabel("Interactions per user")
        ax.set_ylabel("Count (log)")
        p = self.output_dir / "user_interaction_dist.png"
        fig.tight_layout()
        fig.savefig(p, dpi=120)
        plt.close(fig)
        paths.append(str(p))

        # Item popularity (top 30)
        top_items = events.groupby("itemid").size().nlargest(30)
        fig, ax = plt.subplots(figsize=(10, 6))
        top_items.plot(kind="barh", ax=ax, color="#55A868")
        ax.set_title("Top 30 Items by Interactions")
        ax.set_xlabel("Interactions")
        p = self.output_dir / "top_items.png"
        fig.tight_layout()
        fig.savefig(p, dpi=120)
        plt.close(fig)
        paths.append(str(p))

        # Category popularity
        merged = events.merge(
            items[["itemid", "categoryid"]], on="itemid", how="left"
        )
        cat_pop = merged.groupby("categoryid").size().nlargest(20)
        fig, ax = plt.subplots(figsize=(10, 6))
        cat_pop.plot(kind="barh", ax=ax, color="#C44E52")
        ax.set_title("Top 20 Categories by Interactions")
        ax.set_xlabel("Interactions")
        p = self.output_dir / "top_categories.png"
        fig.tight_layout()
        fig.savefig(p, dpi=120)
        plt.close(fig)
        paths.append(str(p))

        return paths
