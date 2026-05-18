"""
Tool Result Models
──────────────────
Pydantic v2 models for tool execution results and traces.
Every tool in the agent's tool registry returns a ToolResult.
"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class ToolStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"
    SKIPPED = "skipped"


class ToolCallRecord(BaseModel):
    """
    Immutable record of a single tool execution attempt.
    These are accumulated in AgentState.tool_calls via operator.add.
    """
    tool_name: str
    attempt: int = Field(default=1, ge=1)
    status: ToolStatus
    started_at: datetime
    completed_at: datetime | None = None
    duration_ms: float | None = None
    input: dict = Field(default_factory=dict)
    output: dict | None = None
    error: str | None = None
    injected_failure: bool = Field(
        default=False,
        description="True if this failure was injected by the simulation engine",
    )


class ToolResult(BaseModel):
    """
    Return type for all agent tools.
    Tools return this instead of raising exceptions — failures are data.
    """
    tool_name: str
    success: bool
    data: dict = Field(default_factory=dict)
    error: str | None = None
    error_type: str | None = None  # timeout | corrupt_data | unavailable | unknown
    duration_ms: float | None = None
    simulated: bool = Field(
        default=True,
        description="Always True — SentinelOps uses simulated data",
    )

    @property
    def failed(self) -> bool:
        return not self.success


class ToolTraceEvent(BaseModel):
    """
    Real-time WebSocket event emitted for each tool execution step.
    Consumed by the frontend trace timeline.
    """
    event_type: str  # tool_called | tool_result | tool_failed | retry_attempt
    incident_id: str
    tool_name: str
    attempt: int
    status: ToolStatus
    timestamp: datetime
    duration_ms: float | None = None
    error: str | None = None
    payload: dict = Field(default_factory=dict)
