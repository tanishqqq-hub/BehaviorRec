"""
Pydantic schemas for API request/response validation.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class RankRequest(BaseModel):
    user_id: int = Field(..., ge=1, description="Visitor/user ID")
    query: str | None = Field(None, max_length=256, description="Optional search query")
    top_k: int = Field(20, ge=1, le=100, description="Number of recommendations")


class ScoreBreakdown(BaseModel):
    content: float = 0.0
    collaborative: float = 0.0
    popularity: float = 0.0
    affinity: float = 0.0
    behavioral: float = 0.0
    final: float = 0.0


class CandidateInfo(BaseModel):
    item_id: int
    sources: list[str]
    content_score: float = 0.0
    cf_score: float = 0.0
    popularity_score: float = 0.0


class RecommendationItem(BaseModel):
    item_id: int
    score: float
    breakdown: ScoreBreakdown
    sources: list[str]


class RankResponse(BaseModel):
    user_id: int
    query: str | None
    intent_type: str | None
    confidence: float | None
    candidates: list[CandidateInfo]
    recommendations: list[RecommendationItem]


class UserProfileResponse(BaseModel):
    user_id: int
    interaction_count: int
    top_categories: dict[int, float]
    preferred_event: str
    activity_level: str
    interests: list[str]


class MetricsResponse(BaseModel):
    system_health: str
    evaluation_metrics: dict
    model_artifacts: dict[str, str]
