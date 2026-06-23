"""
Dataset readiness gate.

Enforces manual confirmation before any dataset-dependent pipeline stage runs.
Does NOT load or process data — only checks file presence and gate status.
Full schema validation is performed in Phase 2 (Dataset Audit).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from src.config.config_manager import ConfigManager
from src.utils.exceptions import DatasetFileMissingError, DatasetNotConfirmedError
from src.utils.paths import ProjectPaths


@dataclass
class DatasetReadinessReport:
    """Result of a dataset readiness check."""

    confirmed: bool
    all_files_present: bool
    missing_files: list[str] = field(default_factory=list)
    present_files: list[str] = field(default_factory=list)
    file_sizes_bytes: dict[str, int] = field(default_factory=dict)

    @property
    def is_ready(self) -> bool:
        return self.confirmed and self.all_files_present

    def summary(self) -> str:
        lines = [
            "Dataset Readiness Report",
            f"  Manual confirmation: {'YES' if self.confirmed else 'NO'}",
            f"  All files present:   {'YES' if self.all_files_present else 'NO'}",
        ]
        if self.missing_files:
            lines.append(f"  Missing files:       {', '.join(self.missing_files)}")
        if self.present_files:
            lines.append(f"  Present files:       {', '.join(self.present_files)}")
        return "\n".join(lines)


class DatasetGate:
    """
    Gatekeeper for dataset-dependent operations.

    Usage (Phase 2+):
        gate = DatasetGate(config)
        gate.assert_ready()  # raises if not confirmed or files missing
    """

    def __init__(self, config: ConfigManager) -> None:
        self.config = config
        self.paths = ProjectPaths.from_config(config)
        gate_cfg = config.get("data", "gate", default={})
        self.confirmation_env_var: str = gate_cfg.get(
            "confirmation_env_var", "DATASET_CONFIRMED"
        )
        self.require_manual_confirmation: bool = gate_cfg.get(
            "require_manual_confirmation", True
        )

    def is_confirmed(self) -> bool:
        if not self.require_manual_confirmation:
            return True
        value = os.getenv(self.confirmation_env_var, "").strip().lower()
        return value in {"1", "true", "yes", "confirmed"}

    def check_files(self) -> DatasetReadinessReport:
        raw_files = self.paths.raw_dataset_files(self.config)
        missing: list[str] = []
        present: list[str] = []
        sizes: dict[str, int] = {}

        for key, path in raw_files.items():
            if path.exists() and path.is_file():
                present.append(key)
                sizes[key] = path.stat().st_size
            else:
                missing.append(f"{key} ({path.name})")

        return DatasetReadinessReport(
            confirmed=self.is_confirmed(),
            all_files_present=len(missing) == 0,
            missing_files=missing,
            present_files=present,
            file_sizes_bytes=sizes,
        )

    def assert_ready(self) -> DatasetReadinessReport:
        """
        Assert dataset is confirmed and all required files exist.

        Raises:
            DatasetNotConfirmedError: Manual confirmation not provided.
            DatasetFileMissingError: One or more required files missing.
        """
        report = self.check_files()

        if not report.confirmed:
            raise DatasetNotConfirmedError(
                "Dataset not confirmed. Set environment variable "
                f"{self.confirmation_env_var}=true after placing files in "
                f"{self.paths.data_raw} and obtaining reviewer approval."
            )

        if not report.all_files_present:
            raise DatasetFileMissingError(
                "Required dataset files missing:\n"
                + "\n".join(f"  - {f}" for f in report.missing_files)
                + f"\n\nPlace RetailRocket files in: {self.paths.data_raw}"
            )

        return report

    @staticmethod
    def required_files_description() -> str:
        return (
            "Required RetailRocket dataset files in data/raw/:\n"
            "  - events.csv\n"
            "  - item_properties_part1.csv\n"
            "  - item_properties_part2.csv\n"
            "  - category_tree.csv"
        )
