"""
Workflow Domain Models
──────────────────────
Pydantic v2 models for workflow control operations.
Used for start/pause/resume/approve API request and response bodies.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.incident import WorkflowStatus


# ── Request Models ────────────────────────────────────────────

class WorkflowStartRequest(BaseModel):
    """Start an investigation workflow for an incident."""
    incident_id: UUID


class WorkflowPauseRequest(BaseModel):
    """Pause a running workflow."""
    incident_id: UUID
    reason: str | None = Field(
        default=None, description="Optional reason for pausing"
    )


class WorkflowResumeRequest(BaseModel):
    """Resume a paused workflow (without an approval decision)."""
    incident_id: UUID


class ApprovalDecision(BaseModel):
    """Human decision on a pending HITL approval request."""
    decision: str = Field(
        ...,
        pattern="^(approved|rejected)$",
        description="Must be 'approved' or 'rejected'",
    )
    operator_note: str | None = Field(
        default=None,
        max_length=500,
        description="Optional operator note recorded with the decision",
    )


# ── Response Models ───────────────────────────────────────────

class PendingApproval(BaseModel):
    """An action awaiting human approval."""
    action_type: str
    target: str
    description: str
    risk_level: str  # high | medium | low
    requested_at: datetime


class WorkflowStatusResponse(BaseModel):
    """Current workflow execution status for an incident."""
    incident_id: UUID
    workflow_status: WorkflowStatus
    current_node: str | None = None
    retry_count: int = 0
    pending_approval: PendingApproval | None = None
    started_at: datetime | None = None
    updated_at: datetime | None = None
    thread_id: str | None = None


class WorkflowActionResponse(BaseModel):
    """Response to a workflow control action (start/pause/resume/approve)."""
    success: bool
    incident_id: UUID
    message: str
    workflow_status: WorkflowStatus
