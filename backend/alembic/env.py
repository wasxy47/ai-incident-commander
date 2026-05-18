"""
Alembic Environment Configuration — SentinelOps
─────────────────────────────────────────────────
Configured for:
  - Auto-reading DATABASE_URL from .env
  - Autogenerate support (all ORM models imported below)
  - Sync psycopg2 driver (Alembic is sync; asyncpg is for the app runtime)
"""
import os
import sys
from logging.config import fileConfig
from pathlib import Path

# ── Ensure app package is importable ──────────────────────────
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# ── Import Base + ALL table models for autogenerate ───────────
from app.db.base import Base  # noqa: F401
from app.db.tables.incidents import IncidentTable, IncidentEventTable  # noqa: F401
from app.db.tables.reports import ReportTable  # noqa: F401
from app.db.tables.memory_entries import MemoryEntryTable  # noqa: F401

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ── Target metadata for autogenerate ────────────────────────────
target_metadata = Base.metadata

# ── Read DATABASE_URL from environment (convert asyncpg → psycopg for sync Alembic)
_db_url = os.environ.get("DATABASE_URL", "")
# Alembic needs a sync driver — convert asyncpg URL to psycopg (psycopg 3)
if _db_url.startswith("postgresql+asyncpg://"):
    _db_url = _db_url.replace("postgresql+asyncpg://", "postgresql+psycopg://", 1)
elif _db_url.startswith("postgresql://"):
    _db_url = _db_url.replace("postgresql://", "postgresql+psycopg://", 1)



# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (generates SQL script)."""
    context.configure(
        url=_db_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()



def run_migrations_online() -> None:
    """Run migrations in 'online' mode (applies to live DB)."""
    from sqlalchemy import create_engine
    connectable = create_engine(_db_url, poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )
        with context.begin_transaction():
            context.run_migrations()



if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
