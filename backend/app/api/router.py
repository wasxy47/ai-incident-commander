"""
SentinelOps API Router
───────────────────────
Root API router that aggregates all sub-routers.
Mounted at /api/v1 in main.py.
"""

from fastapi import APIRouter

from app.api import health, incidents, memory, simulation, websocket, workflow

api_router = APIRouter()

# ── Health / System ───────────────────────────────────────────
api_router.include_router(health.router, prefix="/health", tags=["System"])

# ── Incident Management ───────────────────────────────────────
api_router.include_router(incidents.router, prefix="/incidents", tags=["Incidents"])

# ── Workflow Control ──────────────────────────────────────────
api_router.include_router(workflow.router, prefix="/workflow", tags=["Workflow"])

# ── Simulation & Failure Injection ────────────────────────────
api_router.include_router(simulation.router, prefix="/simulate", tags=["Simulation"])

# ── Memory ────────────────────────────────────────────────────
api_router.include_router(memory.router, prefix="/memory", tags=["Memory"])

# ── WebSocket Streaming ───────────────────────────────────────
# Note: WebSocket routers don't use tags in OpenAPI docs in the same way,
# but we mount it here so it shares the /api/v1 prefix (or you can mount it on the root app).
# In main.py we included api_router with prefix="/api/v1", so WS will be ws://host/api/v1/ws/traces/...
# Wait, the websocket endpoint in websocket.py uses @router.websocket("/traces/{incident_id}").
# If we include it here, it becomes /api/v1/traces/{incident_id}.
api_router.include_router(websocket.router, tags=["WebSocket"])

