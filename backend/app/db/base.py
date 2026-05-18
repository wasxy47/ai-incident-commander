"""
SQLAlchemy Declarative Base
────────────────────────────
Single shared base class for all ORM table models.
Import from here — never create a second Base.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Shared declarative base for all SentinelOps ORM models.
    All table classes in app/db/tables/ inherit from this.
    """
    pass
