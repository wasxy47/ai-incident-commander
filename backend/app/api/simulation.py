"""
Simulation API Endpoints
─────────────────────────
Failure injection and incident scenario trigger endpoints.
These endpoints power the "Failure Injection" panel in the frontend.
"""

import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.db.tables.incidents import IncidentTable, IncidentEventTable
from app.models.incident import IncidentStatus, WorkflowStatus
from app.models.simulation import (
    FailureInjectionRequest,
    FailureInjectionResponse,
    IncidentScenario,
    ScenarioInfo,
    ScenarioTriggerRequest,
    ScenarioTriggerResponse,
    ScenariosListResponse,
)

from app.memory.short_term import (
    save_active_injection,
    delete_active_injection,
    list_active_injections
)

logger = logging.getLogger(__name__)
router = APIRouter()

# ── Scenario definitions ──────────────────────────────────────────────
SCENARIOS: list[ScenarioInfo] = [
    ScenarioInfo(
        id=IncidentScenario.DB_OUTAGE,
        name="Database Outage",
        description="Primary PostgreSQL cluster becomes unreachable, causing 500 errors across all services that depend on it.",
        affected_services=["postgres-primary", "auth-service", "billing-service", "api-gateway"],
        typical_severity="critical",
        typical_tools_involved=["fetch_logs_tool", "fetch_metrics_tool", "restart_service_tool"],
    ),
    ScenarioInfo(
        id=IncidentScenario.MEMORY_LEAK,
        name="Memory Leak",
        description="The recommendation-engine service has a memory leak in the latest deployment, consuming all available heap and causing OOM kills.",
        affected_services=["recommendation-engine", "cache-service"],
        typical_severity="high",
        typical_tools_involved=["fetch_metrics_tool", "deployment_history_tool", "rollback_tool"],
    ),
    ScenarioInfo(
        id=IncidentScenario.API_CASCADE,
        name="API Cascade Failure",
        description="Rate limiter misconfiguration causes auth-service to throttle all downstream requests, triggering a cascade failure.",
        affected_services=["auth-service", "api-gateway", "user-service", "notification-service"],
        typical_severity="critical",
        typical_tools_involved=["fetch_logs_tool", "fetch_metrics_tool", "restart_service_tool", "rollback_tool"],
    ),
    ScenarioInfo(
        id=IncidentScenario.DEPLOYMENT_FAILURE,
        name="Deployment Rollout Failure",
        description="A bad deployment of payment-service v3.2.1 introduces a null pointer exception on checkout requests.",
        affected_services=["payment-service", "checkout-service"],
        typical_severity="high",
        typical_tools_involved=["deployment_history_tool", "fetch_logs_tool", "rollback_tool"],
    ),
    ScenarioInfo(
        id=IncidentScenario.CPU_SPIKE,
        name="CPU Spike",
        description="An unoptimized background job in data-pipeline service causes CPU saturation, degrading overall cluster performance.",
        affected_services=["data-pipeline", "analytics-service"],
        typical_severity="medium",
        typical_tools_involved=["fetch_metrics_tool", "fetch_logs_tool", "restart_service_tool"],
    ),
]

SCENARIO_MAP = {s.id: s for s in SCENARIOS}


@router.get("/scenarios", response_model=ScenariosListResponse)
async def list_scenarios() -> ScenariosListResponse:
    """Return all available pre-built incident simulation scenarios."""
    return ScenariosListResponse(scenarios=SCENARIOS)


@router.post("/trigger", response_model=ScenarioTriggerResponse, status_code=201)
async def trigger_scenario(
    payload: ScenarioTriggerRequest,
    db: AsyncSession = Depends(get_db_session),
) -> ScenarioTriggerResponse:
    """
    Trigger a pre-built incident scenario.
    Creates a real incident record and returns the ID for the frontend to use.
    """
    scenario = SCENARIO_MAP.get(payload.scenario)
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")

    incident = IncidentTable(
        id=uuid.uuid4(),
        title=scenario.name,
        description=scenario.description,
        severity=payload.severity,
        status=IncidentStatus.ACTIVE.value,
        affected_services=scenario.affected_services,
        workflow_status=WorkflowStatus.PENDING.value,
        retry_count=0,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    db.add(incident)
    await db.flush()

    db.add(IncidentEventTable(
        incident_id=incident.id,
        event_type="scenario_triggered",
        payload={"scenario": payload.scenario.value, "severity": payload.severity},
        status="created",
    ))

    logger.info(f"Scenario '{payload.scenario.value}' triggered → incident {incident.id}")

    return ScenarioTriggerResponse(
        success=True,
        scenario=payload.scenario,
        incident_id=str(incident.id),
        incident_title=scenario.name,
        message=f"Incident '{scenario.name}' created successfully. Start workflow to begin investigation.",
    )


@router.post("/inject", response_model=FailureInjectionResponse)
async def inject_failure(
    payload: FailureInjectionRequest,
) -> FailureInjectionResponse:
    """
    Inject a failure condition into a specific tool.
    Persisted to Redis.
    """
    config = {
        "failure_type": payload.failure_type.value,
        "probability": payload.probability,
        "injected_at": datetime.now(timezone.utc).isoformat(),
    }
    await save_active_injection(payload.tool_name, config)
    
    logger.warning(
        f"FAILURE INJECTED: {payload.tool_name} → {payload.failure_type.value} "
        f"({payload.probability * 100:.0f}% probability)"
    )
    return FailureInjectionResponse(
        success=True,
        tool_name=payload.tool_name,
        failure_type=payload.failure_type,
        probability=payload.probability,
        message=f"Failure injection active: {payload.tool_name} will {payload.failure_type.value} with {payload.probability*100:.0f}% probability",
    )


@router.delete("/inject/{tool_name}")
async def remove_injection(tool_name: str) -> dict:
    """Remove an active failure injection."""
    deleted = await delete_active_injection(tool_name)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"No active injection for {tool_name!r}")
    
    logger.info(f"Failure injection cleared for {tool_name}")
    return {"success": True, "tool_name": tool_name, "message": "Injection cleared"}


@router.get("/inject")
async def list_injections() -> dict:
    """List all currently active failure injections."""
    active_injections = await list_active_injections()
    return {"active_injections": active_injections, "total": len(active_injections)}
