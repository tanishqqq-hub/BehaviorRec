"""Tests for ConfigManager."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from src.config.config_manager import ConfigManager, _deep_merge
from src.utils.exceptions import ConfigurationError


class TestDeepMerge:
    def test_merge_nested_dicts(self) -> None:
        base = {"a": {"b": 1, "c": 2}, "d": 3}
        override = {"a": {"c": 99}, "e": 5}
        result = _deep_merge(base, override)
        assert result == {"a": {"b": 1, "c": 99}, "d": 3, "e": 5}

    def test_does_not_mutate_base(self) -> None:
        base = {"a": {"b": 1}}
        override = {"a": {"b": 2}}
        _deep_merge(base, override)
        assert base["a"]["b"] == 1


class TestConfigManager:
    def test_loads_base_config(self, config: ConfigManager) -> None:
        assert config.get("project", "name") is not None
        assert config.get("logging", "level") == "DEBUG"  # dev override

    def test_get_with_default(self, config: ConfigManager) -> None:
        assert config.get("nonexistent", "key", default="fallback") == "fallback"

    def test_require_raises_on_missing(self, config: ConfigManager) -> None:
        with pytest.raises(ConfigurationError, match="Required config key missing"):
            config.require("nonexistent", "key")

    def test_as_dict_returns_copy(self, config: ConfigManager) -> None:
        d1 = config.as_dict()
        d2 = config.as_dict()
        d1["project"]["name"] = "modified"
        assert d2["project"]["name"] != "modified"

    def test_missing_config_raises(self, tmp_path: Path) -> None:
        with pytest.raises(ConfigurationError, match="Config file not found"):
            ConfigManager(config_path=tmp_path / "missing.yaml", load_env_file=False)

    def test_invalid_yaml_raises(self, tmp_path: Path) -> None:
        bad_config = tmp_path / "bad.yaml"
        bad_config.write_text("not: [valid, yaml", encoding="utf-8")
        with pytest.raises(yaml.YAMLError):
            ConfigManager(config_path=bad_config, load_env_file=False)

    def test_unsupported_env_raises(self, project_root: Path) -> None:
        with pytest.raises(ConfigurationError, match="Unsupported APP_ENV"):
            ConfigManager(
                config_path=project_root / "configs" / "config.yaml",
                env="invalid_env",
                load_env_file=False,
            )

    def test_is_development(self, config: ConfigManager) -> None:
        assert config.is_development is True
        assert config.is_production is False
