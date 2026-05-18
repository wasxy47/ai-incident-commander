"""
Memory API Endpoints
─────────────────────
Endpoints for querying both short-term (Redis) and long-term (PostgreSQL) memory.
Phase 2: Long-term queries use the DB. Short-term uses a stub.
Phase 5: Short-term integrates with the full Redis memory manager.
"""

import logging

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.db.tables.memory_entries import MemoryEntryTable
from app.models.memory import (
    ActiveIncidentMemory,
    ActiveMemoryResponse,
    HistoryResponse,
    MemoryEntry,
    MemorySearchResponse,
    MemoryType,
)

logger = logging.getLogger(__name__)
router = APIRouter()


from app.memory.short_term import get_active_incidents_summary

@router.get("/active", response_model=ActiveMemoryResponse)
async def get_active_memory() -> ActiveMemoryResponse:
    """
    Get active short-term memory snapshot for all running incidents.
    Queries Redis.
    """
    active_incidents = await get_active_incidents_summary()
    return ActiveMemoryResponse(active_incidents=active_incidents, total=len(active_incidents))


@router.get("/history", response_model=HistoryResponse)
async def get_memory_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    memory_type: MemoryType | None = Query(default=None),
    db: AsyncSession = Depends(get_db_session),
) -> HistoryResponse:
    """
    Paginated long-term memory history from PostgreSQL.
    Optionally filter by memory_type.
    """
    query = select(MemoryEntryTable).order_by(MemoryEntryTable.created_at.desc())
    if memory_type:
        query = query.where(MemoryEntryTable.memory_type == memory_type.value)

    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await db.execute(query)
    entries = result.scalars().all()

    count_q = select(func.count(MemoryEntryTable.id))
    if memory_type:
        count_q = count_q.where(MemoryEntryTable.memory_type == memory_type.value)
    total = (await db.execute(count_q)).scalar_one()

    return HistoryResponse(
        entries=[
            MemoryEntry(
                id=e.id,
                incident_id=e.incident_id,
                memory_type=MemoryType(e.memory_type),
                content=e.content,
                metadata=e.metadata_,
                created_at=e.created_at,
            )
            for e in entries
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/search", response_model=MemorySearchResponse)
async def search_memory(
    q: str = Query(..., min_length=2, max_length=200, description="Search query"),
    services: str = Query(default="", description="Comma-separated service names to filter"),
    memory_type: MemoryType | None = Query(default=None),
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db_session),
) -> MemorySearchResponse:
    """
    Search long-term memory entries by content (simple ILIKE search).
    Phase 5: Will be enhanced with metadata-based service filtering.
    """
    query = (
        select(MemoryEntryTable)
        .where(MemoryEntryTable.content.ilike(f"%{q}%"))
        .order_by(MemoryEntryTable.created_at.desc())
        .limit(limit)
    )
    if memory_type:
        query = query.where(MemoryEntryTable.memory_type == memory_type.value)

    result = await db.execute(query)
    entries = result.scalars().all()

    return MemorySearchResponse(
        results=[
            MemoryEntry(
                id=e.id,
                incident_id=e.incident_id,
                memory_type=MemoryType(e.memory_type),
                content=e.content,
                metadata=e.metadata_,
                created_at=e.created_at,
            )
            for e in entries
        ],
        total=len(entries),
        query=q,
    )
