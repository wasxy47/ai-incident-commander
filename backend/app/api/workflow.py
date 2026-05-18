"""
Workflow Control API Endpoints
───────────────────────────────
Endpoints for starting, pausing, resuming, and approving workflows.
These endpoints act as the bridge between the frontend and the LangGraph engine.
In Phase 2 the LangGraph calls are stubbed — full integration happens in Phase 3.
"""

import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.db.tables.incidents import IncidentTable, IncidentEventTable
from app.models.workflow import (
    ApprovalDecision,
    WorkflowActionResponse,
    WorkflowStartRequest,
    WorkflowPauseRequest,
    WorkflowResumeRequest,
    WorkflowStatusResponse,
)
from app.models.incident import WorkflowStatus, IncidentStatus

from app.workflow.graph import workflow_app
from app.workflow.state import create_initial_state
from langgraph.types import Command
import asyncio

logger = logging.getLogger(__name__)
router = APIRouter()


async def _get_incident_or_404(
    incident_id: uuid.UUID, db: AsyncSession
) -> IncidentTable:
    """Shared helper: fetch incident or raise 404."""
    result = await db.execute(
        select(IncidentTable).where(IncidentTable.id == incident_id)
    )
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident {incident_id} not found",
        )
    return incident


@router.post("/start", response_model=WorkflowActionResponse)
async def start_workflow(
    payload: WorkflowStartRequest,
    db: AsyncSession = Depends(get_db_session),
) -> WorkflowActionResponse:
    """
    Start the LangGraph investigation workflow for an incident.
    Phase 2: Updates DB status + logs event.
    Phase 3: Will invoke the actual LangGraph graph.
    """
    incident = await _get_incident_or_404(payload.incident_id, db)

    if incident.workflow_status == WorkflowStatus.RUNNING.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Workflow is already running for this incident",
        )

    # Generate LangGraph thread_id (incident-scoped)
    thread_id = f"incident-{incident.id}"
    incident.thread_id = thread_id
    incident.workflow_status = WorkflowStatus.RUNNING.value
    incident.status = IncidentStatus.ACTIVE.value
    incident.updated_at = datetime.now(timezone.utc)

    db.add(IncidentEventTable(
        incident_id=incident.id,
        event_type="workflow_started",
        node_name="triage",
        payload={"thread_id": thread_id},
        status="running",
    ))
    await db.commit() # Commit so incident is available if needed

    logger.info(f"Workflow started for incident {incident.id} (thread: {thread_id})")

    # Initialize Graph State
    initial_state = create_initial_state({
        "id": str(incident.id),
        "title": incident.title,
        "description": incident.description,
        "severity": incident.severity,
        "affected_services": incident.affected_services
    })

    # Run LangGraph workflow in background
    config = {"configurable": {"thread_id": thread_id}}
    
    async def run_graph():
        from app.db.session import get_session_factory
        from app.api.websocket import manager, build_ws_event
        try:
            session_factory = get_session_factory()
            async for step in workflow_app.astream(initial_state, config, stream_mode="updates"):
                for node_name, state_update in step.items():
                    # Format state safely for JSON
                    safe_state = {k: v for k, v in state_update.items() if k not in ["messages"]}
                    
                    # WS broadcast
                    ws_event = build_ws_event("node_completed", str(incident.id), {"node": node_name, "state": safe_state})
                    await manager.broadcast(str(incident.id), ws_event)
                    
                    # Store event in DB
                    async with session_factory() as session:
                        session.add(IncidentEventTable(
                            incident_id=incident.id,
                            event_type="node_completed",
                            node_name=node_name,
                            payload=safe_state,
                            status="success"
                        ))
                        await session.commit()
                        
            # Check if paused/completed
            state_snapshot = await workflow_app.aget_state(config)
            if not state_snapshot.next:
                async with session_factory() as session:
                    db_inc = await session.get(IncidentTable, incident.id)
                    if db_inc:
                        db_inc.workflow_status = "completed"
                        db_inc.status = "resolved"
                        await session.commit()
        except Exception as e:
            logger.error(f"Graph execution failed: {e}")
            import traceback
            traceback.print_exc()
            
    asyncio.create_task(run_graph())

    return WorkflowActionResponse(
        success=True,
        incident_id=incident.id,
        message=f"Workflow started (thread: {thread_id})",
        workflow_status=WorkflowStatus.RUNNING,
    )


@router.post("/pause", response_model=WorkflowActionResponse)
async def pause_workflow(
    payload: WorkflowPauseRequest,
    db: AsyncSession = Depends(get_db_session),
) -> WorkflowActionResponse:
    """Pause a running workflow."""
    incident = await _get_incident_or_404(payload.incident_id, db)

    if incident.workflow_status != WorkflowStatus.RUNNING.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Workflow is not running (current: {incident.workflow_status})",
        )

    incident.workflow_status = WorkflowStatus.PAUSED.value
    incident.status = IncidentStatus.PAUSED.value
    incident.updated_at = datetime.now(timezone.utc)

    db.add(IncidentEventTable(
        incident_id=incident.id,
        event_type="workflow_paused",
        payload={"reason": payload.reason},
        status="paused",
    ))

    return WorkflowActionResponse(
        success=True,
        incident_id=incident.id,
        message="Workflow paused",
        workflow_status=WorkflowStatus.PAUSED,
    )


@router.post("/resume", response_model=WorkflowActionResponse)
async def resume_workflow(
    payload: WorkflowResumeRequest,
    db: AsyncSession = Depends(get_db_session),
) -> WorkflowActionResponse:
    """Resume a paused workflow (no approval decision)."""
    incident = await _get_incident_or_404(payload.incident_id, db)

    if incident.workflow_status != WorkflowStatus.PAUSED.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Workflow is not paused (current: {incident.workflow_status})",
        )

    incident.workflow_status = WorkflowStatus.RUNNING.value
    incident.status = IncidentStatus.ACTIVE.value
    incident.updated_at = datetime.now(timezone.utc)

    db.add(IncidentEventTable(
        incident_id=incident.id,
        event_type="workflow_resumed",
        payload={},
        status="running",
    ))

    return WorkflowActionResponse(
        success=True,
        incident_id=incident.id,
        message="Workflow resumed",
        workflow_status=WorkflowStatus.RUNNING,
    )


@router.get("/status/{incident_id}", response_model=WorkflowStatusResponse)
async def get_workflow_status(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
) -> WorkflowStatusResponse:
    """Get current workflow status for an incident."""
    incident = await _get_incident_or_404(incident_id, db)

    return WorkflowStatusResponse(
        incident_id=incident.id,
        workflow_status=WorkflowStatus(incident.workflow_status),
        retry_count=incident.retry_count,
        thread_id=incident.thread_id,
        started_at=incident.created_at,
        updated_at=incident.updated_at,
    )


@router.post("/approve/{incident_id}", response_model=WorkflowActionResponse)
async def approve_workflow_action(
    incident_id: uuid.UUID,
    payload: ApprovalDecision,
    db: AsyncSession = Depends(get_db_session),
) -> WorkflowActionResponse:
    """
    Submit a human approval decision (approved | rejected).
    Phase 2: Records event in DB.
    Phase 3: Will call Command(resume=decision) on the LangGraph graph.
    """
    incident = await _get_incident_or_404(incident_id, db)

    db.add(IncidentEventTable(
        incident_id=incident.id,
        event_type="approval_received",
        payload={
            "decision": payload.decision,
            "operator_note": payload.operator_note,
        },
        status=payload.decision,
    ))

    if payload.decision == "approved":
        incident.workflow_status = WorkflowStatus.RUNNING.value
        incident.status = IncidentStatus.ACTIVE.value
        new_status = WorkflowStatus.RUNNING
        msg = "Action approved — workflow resuming"
    else:
        incident.workflow_status = WorkflowStatus.RUNNING.value
        new_status = WorkflowStatus.RUNNING
        msg = "Action rejected — agent will re-investigate"

    incident.updated_at = datetime.now(timezone.utc)
    await db.commit()

    # Resume graph execution with the decision
    config = {"configurable": {"thread_id": incident.thread_id}}
    
    async def resume_graph():
        try:
            await workflow_app.ainvoke(Command(resume=payload.decision), config)
        except Exception as e:
            logger.error(f"Graph resume failed: {e}")
            
    asyncio.create_task(resume_graph())

    logger.info(f"Approval {payload.decision} for incident {incident_id}")
    return WorkflowActionResponse(
        success=True,
        incident_id=incident.id,
        message=msg,
        workflow_status=new_status,
    )
