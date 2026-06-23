"""
Dataset schema definitions for RetailRocket CSV files.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.utils.constants import EVENT_TYPES


@dataclass(frozen=True)
class ColumnSpec:
    name: str
    dtype: str
    nullable: bool = True
    description: str = ""


@dataclass(frozen=True)
class DatasetSchema:
    name: str
    file_key: str
    columns: tuple[ColumnSpec, ...]
    description: str = ""

    @property
    def column_names(self) -> list[str]:
        return [col.name for col in self.columns]

    @property
    def required_columns(self) -> list[str]:
        return [col.name for col in self.columns if not col.nullable]


EVENTS_SCHEMA = DatasetSchema(
    name="events",
    file_key="events",
    description="User-item behavioral interaction log",
    columns=(
        ColumnSpec("timestamp", "int64", False, "Unix epoch milliseconds"),
        ColumnSpec("visitorid", "int64", False, "Anonymous visitor identifier"),
        ColumnSpec("event", "string", False, "Interaction type: view, addtocart, transaction"),
        ColumnSpec("itemid", "int64", False, "Product identifier"),
        ColumnSpec(
            "transactionid",
            "string",
            True,
            "Purchase transaction ID (only for transaction events)",
        ),
    ),
)

CATEGORY_TREE_SCHEMA = DatasetSchema(
    name="category_tree",
    file_key="category_tree",
    description="Product category hierarchy",
    columns=(
        ColumnSpec("categoryid", "int64", False, "Category identifier"),
        ColumnSpec(
            "parentid",
            "int64",
            True,
            "Parent category ID (empty for root categories)",
        ),
    ),
)

ITEM_PROPERTIES_SCHEMA = DatasetSchema(
    name="item_properties",
    file_key="item_properties_part1",
    description="Item attribute key-value pairs (EAV format)",
    columns=(
        ColumnSpec("timestamp", "int64", False, "Property assignment timestamp (epoch ms)"),
        ColumnSpec("itemid", "int64", False, "Product identifier"),
        ColumnSpec("property", "string", False, "Property name or numeric property ID"),
        ColumnSpec("value", "string", False, "Property value"),
    ),
)

ALL_SCHEMAS: dict[str, DatasetSchema] = {
    "events": EVENTS_SCHEMA,
    "category_tree": CATEGORY_TREE_SCHEMA,
    "item_properties_part1": ITEM_PROPERTIES_SCHEMA,
    "item_properties_part2": ITEM_PROPERTIES_SCHEMA,
}

DATA_DICTIONARY: dict[str, dict[str, str]] = {
    "events": {
        "timestamp": "Unix epoch milliseconds when the event occurred",
        "visitorid": "Anonymous visitor (user) identifier",
        "event": f"Event type: {', '.join(sorted(EVENT_TYPES))}",
        "itemid": "Product identifier interacted with",
        "transactionid": "Transaction identifier; populated only for purchase events",
    },
    "category_tree": {
        "categoryid": "Unique category identifier",
        "parentid": "Parent category; null/empty for top-level categories",
    },
    "item_properties": {
        "timestamp": "When this property value was recorded",
        "itemid": "Product the property belongs to",
        "property": "Property key (e.g. categoryid, available, or numeric ID)",
        "value": "Property value (string; may encode multiple IDs or numbers)",
    },
}


@dataclass
class RecommendationMapping:
    """Maps dataset entities to recommendation system components."""

    component: str
    source_table: str
    fields: list[str]
    usage: str


RECOMMENDATION_MAPPINGS: list[RecommendationMapping] = [
    RecommendationMapping(
        component="User Identity",
        source_table="events",
        fields=["visitorid"],
        usage="User profiling, collaborative filtering user dimension",
    ),
    RecommendationMapping(
        component="Item Identity",
        source_table="events, item_properties",
        fields=["itemid"],
        usage="Product catalog, content-based retrieval, CF item dimension",
    ),
    RecommendationMapping(
        component="Implicit Feedback",
        source_table="events",
        fields=["event", "timestamp"],
        usage="View/addtocart/transaction weights for ranking labels and CF",
    ),
    RecommendationMapping(
        component="Purchase Signal",
        source_table="events",
        fields=["event", "transactionid"],
        usage="Strongest positive signal for LTR labels and conversion metrics",
    ),
    RecommendationMapping(
        component="Category Hierarchy",
        source_table="category_tree, item_properties",
        fields=["categoryid", "parentid"],
        usage="Category affinity, diversity, content features, intent simulation",
    ),
    RecommendationMapping(
        component="Item Content Features",
        source_table="item_properties",
        fields=["property", "value"],
        usage="TF-IDF content vectors, availability filtering, item metadata",
    ),
    RecommendationMapping(
        component="Temporal Dynamics",
        source_table="events, item_properties",
        fields=["timestamp"],
        usage="Recency features, popularity decay, temporal train/test split",
    ),
]
