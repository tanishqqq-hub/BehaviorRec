#!/usr/bin/env python3
"""Start FastAPI recommendation server."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import uvicorn

from src.api.app import create_app
from src.config.config_manager import ConfigManager


def main() -> None:
    config = ConfigManager()
    api_cfg = config.get("api", default={})
    app = create_app()
    uvicorn.run(
        app,
        host=api_cfg.get("host", "0.0.0.0"),
        port=api_cfg.get("port", 8000),
        reload=False,
    )


if __name__ == "__main__":
    main()
