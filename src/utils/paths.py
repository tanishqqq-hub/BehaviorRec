"""
Centralized project path resolution.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.config.config_manager import ConfigManager


@dataclass(frozen=True)
class ProjectPaths:
    """Resolved absolute paths for all project directories."""

    root: Path
    data_raw: Path
    data_processed: Path
    data_interim: Path
    data_features: Path
    data_models: Path
    artifacts: Path
    logs: Path
    notebooks: Path
    configs: Path

    @classmethod
    def from_config(cls, config: ConfigManager) -> ProjectPaths:
        root = config.project_root
        paths_cfg: dict[str, Any] = config.get("paths", default={})
        data_cfg: dict[str, Any] = paths_cfg.get("data", {})

        def resolve(relative: str) -> Path:
            path = Path(relative)
            return path if path.is_absolute() else (root / path).resolve()

        return cls(
            root=root,
            data_raw=resolve(data_cfg.get("raw", "data/raw")),
            data_processed=resolve(data_cfg.get("processed", "data/processed")),
            data_interim=resolve(data_cfg.get("interim", "data/interim")),
            data_features=resolve(data_cfg.get("features", "data/features")),
            data_models=resolve(data_cfg.get("models", "data/models")),
            artifacts=resolve(data_cfg.get("artifacts", "artifacts")),
            logs=resolve(paths_cfg.get("logs", "logs")),
            notebooks=resolve(paths_cfg.get("notebooks", "notebooks")),
            configs=root / "configs",
        )

    def ensure_directories(self) -> None:
        """Create all data and output directories if they do not exist."""
        for path in (
            self.data_raw,
            self.data_processed,
            self.data_interim,
            self.data_features,
            self.data_models,
            self.artifacts,
            self.logs,
            self.notebooks,
        ):
            path.mkdir(parents=True, exist_ok=True)

    def raw_dataset_files(self, config: ConfigManager) -> dict[str, Path]:
        """Map logical dataset file keys to absolute paths (no I/O)."""
        files_cfg: dict[str, str] = config.get("data", "files", default={})
        return {
            key: self.data_raw / filename
            for key, filename in files_cfg.items()
        }
