"""
FastAPI application — Phase 15.
"""

from __future__ import annotations

import json
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.schemas import (
    CandidateInfo,
    MetricsResponse,
    RankRequest,
    RankResponse,
    RecommendationItem,
    ScoreBreakdown,
    UserProfileResponse,
)
from src.config.config_manager import ConfigManager
from src.pipeline.recommendation_engine import RecommendationEngine
from src.utils.exceptions import ADRCMError
from src.utils.logger import configure_root_logging, get_logger
from src.utils.paths import ProjectPaths

logger = get_logger(__name__)

_engine: RecommendationEngine | None = None
_config: ConfigManager | None = None
_start_time: float = 0.0
_request_count: int = 0


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    global _engine, _config, _start_time
    _config = ConfigManager()
    configure_root_logging(_config.get("logging", default={}))
    _start_time = time.time()
    logger.info("Loading recommendation engine...")
    _engine = RecommendationEngine(_config)
    _engine.load()
    logger.info("API ready.")
    yield
    logger.info("API shutdown.")


def create_app() -> FastAPI:
    config = ConfigManager()
    api_cfg = config.get("api", default={})
    prefix = api_cfg.get("prefix", "/api/v1")

    app = FastAPI(
        title="Intelligent Product Recommendation API",
        version="0.1.0",
        description="Retrieval → Candidate Generation → Ranking → Recommendation",
        lifespan=lifespan,
    )

    origins = api_cfg.get("cors_origins", ["http://localhost:3000"])
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def logging_middleware(request: Request, call_next):  # type: ignore[no-untyped-def]
        global _request_count
        start = time.time()
        response = await call_next(request)
        elapsed = (time.time() - start) * 1000
        _request_count += 1
        logger.info("%s %s %.1fms", request.method, request.url.path, elapsed)
        response.headers["X-Process-Time-Ms"] = f"{elapsed:.1f}"
        return response

    @app.exception_handler(ADRCMError)
    async def adrcm_error_handler(request: Request, exc: ADRCMError) -> JSONResponse:
        logger.error("ADRCMError: %s", exc)
        return JSONResponse(status_code=500, content={"detail": str(exc)})

    @app.get("/health")
    async def health() -> dict:
        return {
            "status": "healthy",
            "uptime_seconds": round(time.time() - _start_time, 1),
            "requests_served": _request_count,
        }

    @app.post(f"{prefix}/predict/rank", response_model=RankResponse)
    async def predict_rank(body: RankRequest) -> RankResponse:
        if _engine is None:
            raise HTTPException(503, "Engine not loaded")
        try:
            result = _engine.recommend(body.user_id, query=body.query, top_k=body.top_k)
        except Exception as exc:
            logger.exception("Rank failed for user %s", body.user_id)
            raise HTTPException(500, str(exc)) from exc

        return RankResponse(
            user_id=body.user_id,
            query=result.query,
            intent_type=result.intent.intent_type if result.intent else None,
            confidence=result.intent.confidence if result.intent else None,
            candidates=[
                CandidateInfo(
                    item_id=c.item_id,
                    sources=c.sources,
                    content_score=c.content_score,
                    cf_score=c.cf_score,
                    popularity_score=c.popularity_score,
                )
                for c in result.candidates
            ],
            recommendations=[
                RecommendationItem(
                    item_id=r.item_id,
                    score=r.final_score,
                    breakdown=ScoreBreakdown(
                        content=r.content_score,
                        collaborative=r.cf_score,
                        popularity=r.popularity_score,
                        affinity=r.affinity_score,
                        behavioral=r.behavioral_score,
                        final=r.final_score,
                    ),
                    sources=r.sources,
                )
                for r in result.recommendations
            ],
        )

    @app.get(f"{prefix}/user/{{user_id}}/profile", response_model=UserProfileResponse)
    async def user_profile(user_id: int) -> UserProfileResponse:
        if _engine is None:
            raise HTTPException(503, "Engine not loaded")
        result = _engine.recommend(user_id, top_k=1)
        if result.profile is None:
            raise HTTPException(
                404,
                f"User {user_id} not found — no interaction history in dataset",
            )
        p = result.profile
        return UserProfileResponse(
            user_id=p.user_id,
            interaction_count=p.interaction_count,
            top_categories=p.top_categories,
            preferred_event=p.preferred_event,
            activity_level=p.activity_level,
            interests=p.interests,
        )

    @app.get(f"{prefix}/metrics", response_model=MetricsResponse)
    async def metrics() -> MetricsResponse:
        paths = ProjectPaths.from_config(_config or ConfigManager())
        eval_path = paths.artifacts / "evaluation_report.json"
        eval_metrics: dict = {}
        if eval_path.exists():
            eval_metrics = json.loads(eval_path.read_text(encoding="utf-8")).get("metrics", {})

        model_dir = paths.data_models
        artifacts = {}
        for name in ["content_retriever.joblib", "cf_retriever.joblib",
                     "popularity_retriever.joblib", "ltr_model.json"]:
            p = model_dir / name
            if p.exists():
                artifacts[name] = str(p)

        return MetricsResponse(
            system_health="healthy" if _engine else "degraded",
            evaluation_metrics=eval_metrics,
            model_artifacts=artifacts,
        )

    return app


app = create_app()
