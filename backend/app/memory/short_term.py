"""
Short-Term Memory (Redis)
─────────────────────────
Provides operational memory for active scenarios and failure injections.
Uses the global Redis client initialized in the FastAPI lifespan.
"""

import json

INJECTIONS_KEY = "sentinelops:injections"


async def get_redis():
    """Get the active Redis connection."""
    from app.main import app_state
    if not app_state.redis:
        raise RuntimeError("Redis connection is not initialized")
    return app_state.redis


async def save_active_injection(tool_name: str, config: dict) -> None:
    """Save a failure injection configuration to Redis."""
    redis = await get_redis()
    await redis.hset(INJECTIONS_KEY, tool_name, json.dumps(config))


async def get_active_injection(tool_name: str) -> dict | None:
    """Retrieve an active failure injection for a tool."""
    from app.main import app_state
    if not app_state.redis:
        return None  # Fail gracefully if Redis is down
        
    redis = await get_redis()
    raw = await redis.hget(INJECTIONS_KEY, tool_name)
    if raw:
        return json.loads(raw)
    return None


async def delete_active_injection(tool_name: str) -> bool:
    """Remove an active failure injection."""
    redis = await get_redis()
    deleted = await redis.hdel(INJECTIONS_KEY, tool_name)
    return deleted > 0


async def list_active_injections() -> dict[str, dict]:
    """List all active failure injections."""
    redis = await get_redis()
    raw_dict = await redis.hgetall(INJECTIONS_KEY)
    return {k: json.loads(v) for k, v in raw_dict.items()}


async def get_active_incidents_summary() -> list[dict]:
    """
    Returns a summary of active incidents.
    In Phase 5, we'll just mock this or pull from Postgres since LangGraph 
    state isn't easily queryable en-masse without the PostgresSaver.
    """
    return []
