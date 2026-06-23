"""
Configuration management with environment overrides and dotenv support.
"""

from __future__ import annotations

import os
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

from src.utils.exceptions import ConfigurationError


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge override dict into base dict."""
    merged = deepcopy(base)
    for key, value in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = deepcopy(value)
    return merged


def _resolve_project_root() -> Path:
    """Resolve project root from env or infer from this file location."""
    env_root = os.getenv("PROJECT_ROOT")
    if env_root:
        return Path(env_root).resolve()
    return Path(__file__).resolve().parents[2]


class ConfigManager:
    """
    Loads YAML configuration with optional environment-specific overrides.

    Resolution order:
    1. Base config (config.yaml)
    2. Environment override (config.{APP_ENV}.yaml)
    3. Environment variables (selected keys)
    """

    SUPPORTED_ENVS = frozenset({"development", "staging", "production"})
    ENV_CONFIG_SUFFIX = {
        "development": "dev",
        "staging": "staging",
        "production": "prod",
    }

    def __init__(
        self,
        config_path: str | Path | None = None,
        env: str | None = None,
        load_env_file: bool = True,
    ) -> None:
        self.project_root = _resolve_project_root()
        if load_env_file:
            load_dotenv(self.project_root / ".env", override=False)

        self.env = (env or os.getenv("APP_ENV", "development")).lower()
        if self.env not in self.SUPPORTED_ENVS:
            raise ConfigurationError(
                f"Unsupported APP_ENV '{self.env}'. "
                f"Expected one of: {sorted(self.SUPPORTED_ENVS)}"
            )

        config_dir = self.project_root / "configs"
        self.config_path = Path(config_path) if config_path else config_dir / "config.yaml"
        if not self.config_path.is_absolute():
            self.config_path = self.project_root / self.config_path

        self.config = self._load_merged_config()
        self._apply_env_overrides()

    def _load_yaml(self, path: Path) -> dict[str, Any]:
        if not path.exists():
            raise ConfigurationError(f"Config file not found: {path}")

        with path.open("r", encoding="utf-8") as handle:
            data = yaml.safe_load(handle)

        if not isinstance(data, dict):
            raise ConfigurationError(f"Invalid config format in {path}: expected mapping")

        return data

    def _load_merged_config(self) -> dict[str, Any]:
        base = self._load_yaml(self.config_path)
        suffix = self.ENV_CONFIG_SUFFIX.get(self.env, self.env)
        env_path = self.config_path.parent / f"config.{suffix}.yaml"
        if env_path.exists():
            override = self._load_yaml(env_path)
            return _deep_merge(base, override)
        return base

    def _apply_env_overrides(self) -> None:
        """Apply selected environment variable overrides."""
        log_level = os.getenv("LOG_LEVEL")
        if log_level:
            self.config.setdefault("logging", {})["level"] = log_level.upper()

        api_host = os.getenv("API_HOST")
        if api_host:
            self.config.setdefault("api", {})["host"] = api_host

        api_port = os.getenv("API_PORT")
        if api_port:
            self.config.setdefault("api", {})["port"] = int(api_port)

        top_k = os.getenv("DEFAULT_TOP_K")
        if top_k:
            self.config.setdefault("recommendation", {})["default_top_k"] = int(top_k)

    def get(self, *keys: str, default: Any = None) -> Any:
        """
        Access nested config values by key path.

        Example:
            config.get("project", "name")
            config.get("logging", "level", default="INFO")
        """
        value: Any = self.config
        for key in keys:
            if not isinstance(value, dict):
                return default
            if key not in value:
                return default
            value = value[key]
        return value

    def require(self, *keys: str) -> Any:
        """Like get(), but raises ConfigurationError if key path is missing."""
        value = self.get(*keys)
        if value is None:
            path = ".".join(keys)
            raise ConfigurationError(f"Required config key missing: {path}")
        return value

    def as_dict(self) -> dict[str, Any]:
        """Return a deep copy of the full configuration."""
        return deepcopy(self.config)

    @property
    def is_production(self) -> bool:
        return self.env == "production"

    @property
    def is_development(self) -> bool:
        return self.env == "development"


@lru_cache(maxsize=1)
def get_config(
    config_path: str | Path | None = None,
    env: str | None = None,
) -> ConfigManager:
    """Return a cached singleton ConfigManager instance."""
    return ConfigManager(config_path=config_path, env=env)
