"""
SentinelOps Backend — FastAPI Application Factory
──────────────────────────────────────────────────
Creates the FastAPI application with:
- Lifespan context manager for startup/shutdown resource management
- CORS middleware configured for frontend URL
- API router mounting at /api/v1
- WebSocket endpoint mounting
- Health check endpoint
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import redis.asyncio as aioredis
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.config import get_settings

logger = logging.getLogger(__name__)

# ── Application State Container ───────────────────────────────
class AppState:
    """Holds shared application resources (DB pool, Redis client, etc.)."""
    redis: aioredis.Redis | None = None


app_state = AppState()


# ── Lifespan: Startup & Shutdown ──────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Manages application lifecycle:
    - Startup: Connect to Redis, initialize DB pool, setup LangSmith
    - Shutdown: Gracefully close all connections
    """
    settings = get_settings()
    logger.info("⚡ SentinelOps starting up...")

    # ── Connect to Redis ──────────────────────────────────────
    try:
        app_state.redis = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=5,
        )
        await app_state.redis.ping()
        logger.info("✅ Redis connection established")
    except Exception as e:
        logger.warning(f"⚠️  Redis connection failed (will retry on demand): {e}")

    # ── Configure LangSmith Tracing ───────────────────────────
    import os
    os.environ["LANGCHAIN_TRACING_V2"] = str(settings.langchain_tracing_v2).lower()
    os.environ["LANGCHAIN_API_KEY"] = settings.langchain_api_key
    os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project
    os.environ["LANGCHAIN_ENDPOINT"] = settings.langchain_endpoint
    logger.info(f"✅ LangSmith tracing configured (project: {settings.langchain_project})")

    logger.info("🚀 SentinelOps is operational")

    yield  # Application runs here

    # ── Shutdown: Close connections ───────────────────────────
    logger.info("🔽 SentinelOps shutting down...")
    if app_state.redis:
        await app_state.redis.aclose()
        logger.info("✅ Redis connection closed")
    logger.info("✅ Shutdown complete")


# ── Application Factory ───────────────────────────────────────
def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="SentinelOps API",
        description=(
            "Cinematic autonomous AI incident commander simulator. "
            "Powering the ShadowScale incident response platform."
        ),
        version="0.1.0",
        docs_url="/api/docs" if not settings.is_production else None,
        redoc_url="/api/redoc" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # ── CORS Middleware ───────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Mount API Router ──────────────────────────────────────
    app.include_router(api_router, prefix="/api/v1")

    return app


# ── Application Instance ──────────────────────────────────────
app = create_app()


@app.get("/", tags=["Root"])
async def root() -> dict:
    """Root endpoint — confirms the API is alive."""
    return {
        "service": "SentinelOps API",
        "status": "operational",
        "version": "0.1.0",
        "docs": "/api/docs",
    }
