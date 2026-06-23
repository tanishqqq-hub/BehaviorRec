"""
Application-wide constants.
"""

from __future__ import annotations

# RetailRocket event types
EVENT_VIEW = "view"
EVENT_ADD_TO_CART = "addtocart"
EVENT_TRANSACTION = "transaction"

EVENT_TYPES = frozenset({EVENT_VIEW, EVENT_ADD_TO_CART, EVENT_TRANSACTION})

# Event weights for implicit feedback scoring (used in later phases)
EVENT_WEIGHTS: dict[str, float] = {
    EVENT_VIEW: 1.0,
    EVENT_ADD_TO_CART: 3.0,
    EVENT_TRANSACTION: 5.0,
}

# Dataset file keys (logical names in config)
DATASET_FILE_KEYS = frozenset({
    "events",
    "category_tree",
    "item_properties_part1",
    "item_properties_part2",
})

# Recommendation pipeline stages
STAGE_RETRIEVAL = "retrieval"
STAGE_CANDIDATE_GENERATION = "candidate_generation"
STAGE_RANKING = "ranking"
STAGE_RECOMMENDATION = "recommendation"

PIPELINE_STAGES = (
    STAGE_RETRIEVAL,
    STAGE_CANDIDATE_GENERATION,
    STAGE_RANKING,
    STAGE_RECOMMENDATION,
)

# Default hyperparameters
DEFAULT_RANDOM_SEED = 42
DEFAULT_TOP_K = 20
DEFAULT_CANDIDATE_POOL_SIZE = 500
