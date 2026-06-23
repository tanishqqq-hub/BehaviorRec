"""Pytest configuration and shared fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.config.config_manager import ConfigManager


@pytest.fixture
def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


@pytest.fixture
def config(project_root: Path) -> ConfigManager:
    return ConfigManager(
        config_path=project_root / "configs" / "config.yaml",
        env="development",
        load_env_file=False,
    )
