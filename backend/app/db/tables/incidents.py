"""
Incidents + Incident Events ORM Tables
────────────────────────────────────────
SQLAlchemy ORM models for:
  - incidents: master incident records
  - incident_events: chronological event log per incident
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    ARRAY,
    JSON,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class IncidentTable(Base):
    """
    Master incident record.
    One row per incident; the LangGraph thread_id links to LG checkpoints.
    """
    __tablename__ = "incidents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active")
    affected_services: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False)
    workflow_status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="pending"
    )
    thread_id: Mapped[str | None] = mapped_column(String(100), unique=True, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )
    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Relationships
    events: Mapped[list["IncidentEventTable"]] = relationship(
        "IncidentEventTable", back_populates="incident", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Incident id={self.id} title={self.title!r} severity={self.severity}>"


class IncidentEventTable(Base):
    """
    Chronological event log for an incident.
    Every node execution, tool call, and state transition is recorded here.
    """
    __tablename__ = "incident_events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    incident_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("incidents.id", ondelete="CASCADE"),
        nullable=False,
    )
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    node_name: Mapped[str | None] = mapped_column(String(50), nullable=True)
    tool_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    duration_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    # Relationship
    incident: Mapped["IncidentTable"] = relationship(
        "IncidentTable", back_populates="events"
    )

    __table_args__ = (
        Index("idx_events_incident_time", "incident_id", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<IncidentEvent type={self.event_type} incident={self.incident_id}>"
