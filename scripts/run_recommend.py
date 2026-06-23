#!/usr/bin/env python3
"""CLI for end-to-end recommendations — Phase 14."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config.config_manager import ConfigManager
from src.pipeline.recommendation_engine import RecommendationEngine
from src.utils.logger import configure_root_logging, get_logger

logger = get_logger(__name__)


def main() -> int:
    parser = argparse.ArgumentParser(description="Get ranked recommendations for a user")
    parser.add_argument("--user-id", type=int, required=True, help="Visitor/user ID")
    parser.add_argument("--query", type=str, default=None, help="Optional search query")
    parser.add_argument("--top-k", type=int, default=20, help="Number of recommendations")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    config = ConfigManager()
    configure_root_logging(config.get("logging", default={}))

    engine = RecommendationEngine.from_config(config)
    result = engine.recommend(args.user_id, query=args.query, top_k=args.top_k)

    if args.json:
        payload = {
            "user_id": result.user_id,
            "query": result.query,
            "intent": {
                "type": result.intent.intent_type if result.intent else None,
                "confidence": result.intent.confidence if result.intent else None,
            },
            "recommendations": [
                {
                    "item_id": r.item_id,
                    "score": r.final_score,
                    "sources": r.sources,
                }
                for r in result.recommendations
            ],
        }
        print(json.dumps(payload, indent=2))
        return 0

    print(f"User: {result.user_id}")
    print(f"Query: {result.query}")
    if result.intent:
        print(f"Intent: {result.intent.intent_type} (confidence={result.intent.confidence})")
    print(f"\nTop {len(result.recommendations)} recommendations:")
    for i, r in enumerate(result.recommendations, 1):
        print(f"  {i:2d}. item={r.item_id}  score={r.final_score:.4f}  sources={r.sources}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
