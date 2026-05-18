"""
Long-Term Memory (PostgreSQL)
─────────────────────────────
Handles saving and retrieving past incident resolutions and root causes.
Allows the agent to search for similar past incidents during root cause analysis.
"""

import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.tables.memory_entries import MemoryEntryTable
from app.models.memory import MemoryType

logger = logging.getLogger(__name__)


async def save_memory_entry(
    db: AsyncSession,
    incident_id: str,
    memory_type: MemoryType,
    content: str,
    metadata: dict | None = None
) -> None:
    """Save a new long-term memory entry."""
    entry = MemoryEntryTable(
        incident_id=incident_id,
        memory_type=memory_type.value,
        content=content,
        metadata_=metadata or {}
    )
    db.add(entry)
    await db.commit()
    logger.info(f"Saved {memory_type.value} memory for incident {incident_id}")


async def search_similar_incidents(
    db: AsyncSession,
    query: str,
    limit: int = 5
) -> list[dict]:
    """
    Search past memory entries for similar incidents.
    Uses ILIKE for basic text matching in Phase 5.
    Can be upgraded to pgvector embeddings in the future.
    """
    # Simple keyword extraction from query to improve ILIKE matching
    # (In a real system, we'd use Full Text Search or Vector Embeddings)
    keywords = [word.lower() for word in query.split() if len(word) > 4][:3]
    
    stmt = select(MemoryEntryTable)
    
    if keywords:
        # Build OR conditions for keywords
        from sqlalchemy import or_
        conditions = [MemoryEntryTable.content.ilike(f"%{kw}%") for kw in keywords]
        stmt = stmt.where(or_(*conditions))
        
    stmt = stmt.order_by(MemoryEntryTable.created_at.desc()).limit(limit)
    
    result = await db.execute(stmt)
    entries = result.scalars().all()
    
    return [
        {
            "id": str(e.id),
            "incident_id": str(e.incident_id),
            "type": e.memory_type,
            "content": e.content,
            "created_at": e.created_at.isoformat()
        }
        for e in entries
    ]
