"""Tests for logging utilities."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from src.utils.exceptions import LoggingSetupError
from src.utils.logger import configure_root_logging, get_logger


class TestGetLogger:
    def test_returns_logger_with_handlers(self, tmp_path: Path) -> None:
        logger = get_logger(
            "test_logger_handlers",
            log_dir=tmp_path,
            log_file="test.log",
            level="DEBUG",
        )
        assert logger.name == "test_logger_handlers"
        assert len(logger.handlers) == 2  # console + file
        assert logger.level == logging.DEBUG

    def test_idempotent_handler_attachment(self, tmp_path: Path) -> None:
        name = "test_logger_idempotent"
        logger1 = get_logger(name, log_dir=tmp_path, log_file="test.log")
        logger2 = get_logger(name, log_dir=tmp_path, log_file="test.log")
        assert logger1 is logger2
        assert len(logger1.handlers) == 2

    def test_file_only_mode(self, tmp_path: Path) -> None:
        logger = get_logger(
            "test_file_only",
            log_dir=tmp_path,
            log_file="file_only.log",
            console_enabled=False,
            file_enabled=True,
        )
        assert len(logger.handlers) == 1
        assert (tmp_path / "file_only.log").exists()

    def test_invalid_level_raises(self) -> None:
        with pytest.raises(LoggingSetupError, match="Invalid log level"):
            get_logger("bad_level", level="NOT_A_LEVEL")

    def test_logger_writes_to_file(self, tmp_path: Path) -> None:
        logger = get_logger(
            "test_write",
            log_dir=tmp_path,
            log_file="write_test.log",
            console_enabled=False,
        )
        logger.info("test message")
        content = (tmp_path / "write_test.log").read_text(encoding="utf-8")
        assert "test message" in content


class TestConfigureRootLogging:
    def test_configures_ad_rcm_logger(self, tmp_path: Path) -> None:
        configure_root_logging({
            "level": "INFO",
            "log_dir": str(tmp_path),
            "log_file": "root.log",
        })
        logger = logging.getLogger("ad_rcm")
        assert len(logger.handlers) >= 1
