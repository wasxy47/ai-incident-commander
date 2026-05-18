"""
Memory Domain Models
────────────────────
Pydantic v2 models for the memory layer (Redis + PostgreSQL).
Used for memory API endpoints and the unified memory manager.
"""

from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field


class MemoryType(str, Enum):
    ROOT_CAUSE = "root_cause"
    PATTERN = "pattern"
    RESOLUTION = "resolution"
    LESSON = "lesson"


# ── Short-term (Redis) Models ────────────────────────────────

class ActiveIncidentMemory(BaseModel):
    """Snapshot of an active incident's Redis memory."""
    incident_id: str
    current_node: str | None = None
    workflow_status: str | None = None
    retry_count: int = 0
    hypotheses: list[dict] = Field(default_factory=list)
    tool_retries: dict[str, int] = Field(default_factory=dict)
    is_paused: bool = False
    last_updated: str | None = None


class ActiveMemoryResponse(BaseModel):
    """Response for GET /memory/active."""
    active_incidents: list[ActiveIncidentMemory]
    total: int


# ── Long-term (PostgreSQL) Models ────────────────────────────

class MemoryEntry(BaseModel):
    """A single searchable long-term memory entry."""
    id: UUID
    incident_id: UUID | None = None
    memory_type: MemoryType
    content: str
    metadata: dict = Field(default_factory=dict)
    created_at: datetime

    model_config = {"from_attributes": True}


class MemorySearchRequest(BaseModel):
    """Query parameters for memory search."""
    query: str = Field(..., min_length=2, max_length=200)
    services: list[str] = Field(default_factory=list)
    memory_type: MemoryType | None = None
    limit: int = Field(default=10, ge=1, le=50)


class MemorySearchResponse(BaseModel):
    """Search results from long-term memory."""
    results: list[MemoryEntry]
    total: int
    query: str


class HistoryResponse(BaseModel):
    """Paginated long-term incident history."""
    entries: list[MemoryEntry]
    total: int
    page: int
    page_size: int
