"""
Structured logging with console and rotating file handlers.
"""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

from src.utils.exceptions import LoggingSetupError

_LOG_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


def _parse_level(level: str | int) -> int:
    if isinstance(level, int):
        return level
    normalized = level.upper()
    if normalized not in _LOG_LEVELS:
        raise LoggingSetupError(f"Invalid log level: {level}")
    return _LOG_LEVELS[normalized]


def get_logger(
    name: str,
    log_dir: str | Path = "logs",
    log_file: str = "app.log",
    level: str | int = "INFO",
    log_format: str | None = None,
    date_format: str = "%Y-%m-%d %H:%M:%S",
    rotation_enabled: bool = True,
    max_bytes: int = 10_485_760,
    backup_count: int = 5,
    console_enabled: bool = True,
    file_enabled: bool = True,
) -> logging.Logger:
    """
    Create or return a configured logger with console and optional file output.

    Handlers are attached only once per logger name to avoid duplicate logs.
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(_parse_level(level))
    logger.propagate = False

    formatter = logging.Formatter(
        fmt=log_format
        or "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt=date_format,
    )

    if console_enabled:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        console_handler.setLevel(_parse_level(level))
        logger.addHandler(console_handler)

    if file_enabled:
        resolved_dir = Path(log_dir)
        resolved_dir.mkdir(parents=True, exist_ok=True)
        log_path = resolved_dir / log_file

        if rotation_enabled:
            file_handler: logging.Handler = RotatingFileHandler(
                log_path,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding="utf-8",
            )
        else:
            file_handler = logging.FileHandler(log_path, encoding="utf-8")

        file_handler.setFormatter(formatter)
        file_handler.setLevel(_parse_level(level))
        logger.addHandler(file_handler)

    return logger


def configure_root_logging(config: dict[str, Any] | None = None) -> None:
    """
    Configure the root application logger from a logging config section.

    Expected keys: level, log_dir, log_file, format, date_format, rotation,
    console, file.
    """
    cfg = config or {}
    level = cfg.get("level", "INFO")
    log_dir = cfg.get("log_dir", "logs")
    log_file = cfg.get("log_file", "app.log")
    rotation = cfg.get("rotation", {})
    console_cfg = cfg.get("console", {})
    file_cfg = cfg.get("file", {})

    get_logger(
        name="ad_rcm",
        log_dir=log_dir,
        log_file=log_file,
        level=level,
        log_format=cfg.get("format"),
        date_format=cfg.get("date_format", "%Y-%m-%d %H:%M:%S"),
        rotation_enabled=rotation.get("enabled", True),
        max_bytes=rotation.get("max_bytes", 10_485_760),
        backup_count=rotation.get("backup_count", 5),
        console_enabled=console_cfg.get("enabled", True),
        file_enabled=file_cfg.get("enabled", True),
    )

    logging.getLogger("ad_rcm").info("Root logging configured (level=%s)", level)
