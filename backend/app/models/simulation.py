"""
Simulation Domain Models
────────────────────────
Pydantic v2 models for the simulation engine.
Used by the failure injection API and scenario trigger endpoints.
"""

from enum import Enum

from pydantic import BaseModel, Field


class IncidentScenario(str, Enum):
    DB_OUTAGE = "db_outage"
    MEMORY_LEAK = "memory_leak"
    API_CASCADE = "api_cascade"
    DEPLOYMENT_FAILURE = "deployment_failure"
    CPU_SPIKE = "cpu_spike"


class FailureType(str, Enum):
    TIMEOUT = "timeout"
    CORRUPT_DATA = "corrupt_data"
    UNAVAILABLE = "unavailable"
    PARTIAL = "partial"


class FailureInjectionRequest(BaseModel):
    """Inject a specific failure into a tool."""
    tool_name: str = Field(
        ...,
        description="Tool to inject failure into (e.g. fetch_metrics_tool)",
    )
    failure_type: FailureType
    probability: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="Probability (0-1) that the failure triggers on each call",
    )


class FailureInjectionResponse(BaseModel):
    """Confirmation of a failure injection being activated."""
    success: bool
    tool_name: str
    failure_type: FailureType
    probability: float
    message: str


class ScenarioTriggerRequest(BaseModel):
    """Trigger a pre-built incident simulation scenario."""
    scenario: IncidentScenario
    severity: str = Field(
        default="high",
        pattern="^(critical|high|medium|low)$",
    )


class ScenarioTriggerResponse(BaseModel):
    """Response after triggering an incident scenario."""
    success: bool
    scenario: IncidentScenario
    incident_id: str
    incident_title: str
    message: str


class ScenarioInfo(BaseModel):
    """Metadata about a pre-built scenario."""
    id: IncidentScenario
    name: str
    description: str
    affected_services: list[str]
    typical_severity: str
    typical_tools_involved: list[str]


class ScenariosListResponse(BaseModel):
    """List of all available simulation scenarios."""
    scenarios: list[ScenarioInfo]
