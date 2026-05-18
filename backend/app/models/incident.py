"""
Incident Domain Models
──────────────────────
Pydantic v2 models for the Incident domain entity.
Used for API request/response validation and serialization.
"""

from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class IncidentSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class IncidentStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    RESOLVED = "resolved"
    FAILED = "failed"


class WorkflowStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"


# ── Request Models ────────────────────────────────────────────

class IncidentCreate(BaseModel):
    """Payload to create a new incident."""
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)
    severity: IncidentSeverity
    affected_services: list[str] = Field(..., min_length=1)
    auto_start: bool = Field(
        default=True,
        description="If true, immediately starts the LangGraph investigation workflow",
    )


class IncidentUpdate(BaseModel):
    """Payload for partial incident updates."""
    status: IncidentStatus | None = None
    severity: IncidentSeverity | None = None


# ── Response Models ───────────────────────────────────────────

class IncidentSummary(BaseModel):
    """Compact incident representation for list views."""
    id: UUID
    title: str
    severity: IncidentSeverity
    status: IncidentStatus
    affected_services: list[str]
    workflow_status: WorkflowStatus
    created_at: datetime
    resolved_at: datetime | None = None

    model_config = {"from_attributes": True}


class IncidentDetail(BaseModel):
    """Full incident representation including workflow metadata."""
    id: UUID
    title: str
    description: str
    severity: IncidentSeverity
    status: IncidentStatus
    affected_services: list[str]
    workflow_status: WorkflowStatus
    thread_id: str | None = None
    retry_count: int = 0
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None = None

    model_config = {"from_attributes": True}


class IncidentEvent(BaseModel):
    """A single chronological event in the incident timeline."""
    id: UUID
    incident_id: UUID
    event_type: str
    node_name: str | None = None
    tool_name: str | None = None
    payload: dict = Field(default_factory=dict)
    status: str | None = None
    duration_ms: float | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Collection Response Models ────────────────────────────────

class IncidentListResponse(BaseModel):
    """Paginated list of incidents."""
    incidents: list[IncidentSummary]
    total: int


class IncidentTimelineResponse(BaseModel):
    """Chronological event timeline for an incident."""
    incident_id: UUID
    events: list[IncidentEvent]
    total: int
