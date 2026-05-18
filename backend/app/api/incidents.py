"""
Incidents API Endpoints
────────────────────────
CRUD endpoints for incident management.
POST /incidents also optionally triggers the workflow.
"""

import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.db.tables.incidents import IncidentTable, IncidentEventTable
from app.models.incident import (
    IncidentCreate,
    IncidentDetail,
    IncidentEvent,
    IncidentListResponse,
    IncidentStatus,
    IncidentSummary,
    IncidentTimelineResponse,
    IncidentUpdate,
    WorkflowStatus,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("", response_model=IncidentListResponse)
async def list_incidents(
    db: AsyncSession = Depends(get_db_session),
) -> IncidentListResponse:
    """List all incidents, sorted by created_at descending."""
    result = await db.execute(
        select(IncidentTable).order_by(IncidentTable.created_at.desc())
    )
    rows = result.scalars().all()

    count_result = await db.execute(select(func.count(IncidentTable.id)))
    total = count_result.scalar_one()

    return IncidentListResponse(
        incidents=[IncidentSummary.model_validate(r) for r in rows],
        total=total,
    )


@router.post("", response_model=IncidentDetail, status_code=status.HTTP_201_CREATED)
async def create_incident(
    payload: IncidentCreate,
    db: AsyncSession = Depends(get_db_session),
) -> IncidentDetail:
    """
    Create a new incident.
    If auto_start=True, the workflow will be started via POST /workflow/start
    (the frontend calls that separately after receiving the incident_id).
    """
    incident = IncidentTable(
        id=uuid.uuid4(),
        title=payload.title,
        description=payload.description,
        severity=payload.severity.value,
        status=IncidentStatus.ACTIVE.value,
        affected_services=payload.affected_services,
        workflow_status=WorkflowStatus.PENDING.value,
        retry_count=0,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    db.add(incident)
    await db.flush()

    # Log creation event
    event = IncidentEventTable(
        incident_id=incident.id,
        event_type="incident_created",
        payload={"title": incident.title, "severity": incident.severity},
        status="created",
    )
    db.add(event)

    logger.info(f"Created incident {incident.id}: {incident.title!r}")
    return IncidentDetail.model_validate(incident)


@router.delete("/all", response_model=dict)
async def clear_all_incidents(
    db: AsyncSession = Depends(get_db_session),
) -> dict:
    """Clear all incidents and related events from the database."""
    await db.execute(IncidentEventTable.__table__.delete())
    await db.execute(IncidentTable.__table__.delete())
    await db.commit()
    logger.info("Cleared all incidents from the database")
    return {"status": "success", "message": "All incidents cleared"}

@router.get("/{incident_id}", response_model=IncidentDetail)
async def get_incident(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
) -> IncidentDetail:
    """Get full details for a single incident."""
    result = await db.execute(
        select(IncidentTable).where(IncidentTable.id == incident_id)
    )
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident {incident_id} not found",
        )
    return IncidentDetail.model_validate(incident)


@router.patch("/{incident_id}", response_model=IncidentDetail)
async def update_incident(
    incident_id: uuid.UUID,
    payload: IncidentUpdate,
    db: AsyncSession = Depends(get_db_session),
) -> IncidentDetail:
    """Partially update an incident (status or severity)."""
    result = await db.execute(
        select(IncidentTable).where(IncidentTable.id == incident_id)
    )
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")

    if payload.status is not None:
        incident.status = payload.status.value
    if payload.severity is not None:
        incident.severity = payload.severity.value
    incident.updated_at = datetime.now(timezone.utc)

    return IncidentDetail.model_validate(incident)


@router.get("/{incident_id}/timeline", response_model=IncidentTimelineResponse)
async def get_incident_timeline(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
) -> IncidentTimelineResponse:
    """Get the chronological event timeline for an incident."""
    # Verify incident exists
    inc_result = await db.execute(
        select(IncidentTable.id).where(IncidentTable.id == incident_id)
    )
    if not inc_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")

    events_result = await db.execute(
        select(IncidentEventTable)
        .where(IncidentEventTable.incident_id == incident_id)
        .order_by(IncidentEventTable.created_at.asc())
    )
    events = events_result.scalars().all()

    return IncidentTimelineResponse(
        incident_id=incident_id,
        events=[IncidentEvent.model_validate(e) for e in events],
        total=len(events),
    )


@router.delete("/all", response_model=dict)
async def clear_all_incidents(
    db: AsyncSession = Depends(get_db_session),
) -> dict:
    """Clear all incidents and their events from the database (for testing/cleanup)."""
    # Delete all incident events first (due to foreign key constraints if any)
    await db.execute(IncidentEventTable.__table__.delete())
    # Delete all incidents
    await db.execute(IncidentTable.__table__.delete())
    
    logger.info("All incidents and events have been cleared from the database")
    return {"success": True, "message": "All incidents cleared"}

