"""
Application entry point.

Phase 1: Initializes configuration, logging, and project directories.
Dataset-dependent pipelines are gated until manual reviewer confirmation.
"""

from __future__ import annotations

import sys

from src import __project_name__, __version__
from src.config.config_manager import ConfigManager
from src.utils.dataset_gate import DatasetGate
from src.utils.logger import configure_root_logging, get_logger
from src.utils.paths import ProjectPaths


def main() -> int:
    """Bootstrap the recommendation platform foundation."""
    config = ConfigManager()
    configure_root_logging(config.get("logging", default={}))

    logger = get_logger(__name__)
    paths = ProjectPaths.from_config(config)
    paths.ensure_directories()

    project_name = config.get("project", "name", default=__project_name__)
    environment = config.get("project", "environment", default="development")

    logger.info("=" * 60)
    logger.info("Starting: %s", project_name)
    logger.info("Version:  %s", __version__)
    logger.info("Environment: %s", environment)
    logger.info("Project root: %s", paths.root)
    logger.info("=" * 60)

    gate = DatasetGate(config)
    report = gate.check_files()

    logger.info("Dataset gate status:")
    logger.info("  Manual confirmation required: %s", gate.require_manual_confirmation)
    logger.info("  Confirmed: %s", report.confirmed)
    logger.info("  Files present: %s", report.all_files_present)

    if report.present_files:
        for key in report.present_files:
            size_mb = report.file_sizes_bytes.get(key, 0) / (1024 * 1024)
            logger.info("  [OK] %s (%.2f MB)", key, size_mb)

    if report.missing_files:
        for missing in report.missing_files:
            logger.warning("  [MISSING] %s", missing)

    if not report.is_ready:
        logger.warning(
            "Dataset pipeline is LOCKED. %s",
            DatasetGate.required_files_description(),
        )
        logger.warning(
            "Obtain reviewer approval, then set %s=true to unlock.",
            gate.confirmation_env_var,
        )
    else:
        logger.info("Dataset gate: READY (awaiting Phase 2 approval to proceed)")

    logger.info("Phase 1 foundation initialized successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
