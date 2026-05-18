"""
SentinelOps Backend Configuration
──────────────────────────────────
Central settings module using Pydantic Settings v2.
All configuration is loaded from environment variables / .env file.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings — single source of truth for all configuration.
    Values are loaded from environment variables, with .env file fallback.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────
    app_name: str = Field(default="SentinelOps", description="Application name")
    app_env: Literal["development", "staging", "production"] = Field(
        default="development"
    )
    debug: bool = Field(default=True)
    port: int = Field(default=8000)
    frontend_url: str = Field(default="http://localhost:3000")

    # ── LLM Provider (Groq) ──────────────────────────────────
    groq_api_key: str = Field(description="Groq API key")
    groq_model: str = Field(default="llama-3.3-70b-versatile")
    groq_temperature: float = Field(default=0.1, ge=0.0, le=2.0)
    groq_max_tokens: int = Field(default=4096, gt=0)

    # ── LangSmith Observability ───────────────────────────────
    langchain_tracing_v2: bool = Field(default=True)
    langchain_api_key: str = Field(description="LangSmith API key")
    langchain_project: str = Field(default="sentinelops")
    langchain_endpoint: str = Field(default="https://api.smith.langchain.com")

    # ── Redis (Upstash) ──────────────────────────────────────
    redis_url: str = Field(description="Redis connection URL (rediss:// for TLS)")

    # ── PostgreSQL ────────────────────────────────────────────
    database_url: str = Field(description="Async PostgreSQL connection URL (asyncpg)")
    langgraph_db_url: str = Field(
        description="Sync PostgreSQL URL for LangGraph checkpointer (psycopg)"
    )

    # ── Workflow Configuration ────────────────────────────────
    max_retries: int = Field(default=3, ge=1, le=10)
    retry_backoff_base: float = Field(default=2.0, gt=0)
    workflow_timeout: int = Field(default=300, description="Workflow timeout in seconds")

    # ── Simulation Engine ─────────────────────────────────────
    simulation_failure_rate: float = Field(
        default=0.3,
        ge=0.0,
        le=1.0,
        description="Base probability of random tool failure in simulation",
    )
    simulation_latency_ms: int = Field(
        default=500, ge=0, description="Simulated tool latency in milliseconds"
    )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @computed_field  # type: ignore[prop-decorator]
    @property
    def cors_origins(self) -> list[str]:
        if self.is_production:
            return [self.frontend_url]
        return [
            self.frontend_url,
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Returns cached Settings singleton.
    Use this function everywhere to avoid re-parsing .env on each call.
    """
    return Settings()
