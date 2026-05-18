"""
Health Check Endpoints
───────────────────────
System health and readiness endpoints.
Used by deployment platforms and monitoring.
"""

import time
from typing import Literal

import redis.asyncio as aioredis
from fastapi import APIRouter
from pydantic import BaseModel

from app.config import get_settings

router = APIRouter()

START_TIME = time.time()


class ServiceStatus(BaseModel):
    """Status of an individual backing service."""
    name: str
    status: Literal["healthy", "degraded", "unreachable"]
    latency_ms: float | None = None
    detail: str | None = None


class HealthResponse(BaseModel):
    """Full system health response."""
    status: Literal["healthy", "degraded", "unhealthy"]
    version: str = "0.1.0"
    uptime_seconds: float
    environment: str
    services: list[ServiceStatus]


@router.get("", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Comprehensive health check.
    Pings all backing services and returns aggregate status.
    """
    settings = get_settings()
    services: list[ServiceStatus] = []

    # ── Check Redis ───────────────────────────────────────────
    redis_status = await _check_redis(settings.redis_url)
    services.append(redis_status)

    # ── Aggregate Status ──────────────────────────────────────
    statuses = {s.status for s in services}
    if all(s == "healthy" for s in statuses):
        overall = "healthy"
    elif "unreachable" in statuses:
        overall = "unhealthy"
    else:
        overall = "degraded"

    return HealthResponse(
        status=overall,
        uptime_seconds=round(time.time() - START_TIME, 2),
        environment=settings.app_env,
        services=services,
    )


@router.get("/ping")
async def ping() -> dict:
    """Lightweight liveness probe — returns immediately."""
    return {"ping": "pong", "service": "sentinelops-api"}


# ── Helpers ───────────────────────────────────────────────────
async def _check_redis(url: str) -> ServiceStatus:
    """Ping Redis and measure latency."""
    try:
        client = aioredis.from_url(url, socket_connect_timeout=3)
        start = time.time()
        await client.ping()
        latency = round((time.time() - start) * 1000, 2)
        await client.aclose()
        return ServiceStatus(name="redis", status="healthy", latency_ms=latency)
    except Exception as e:
        return ServiceStatus(
            name="redis", status="unreachable", detail=str(e)
        )
