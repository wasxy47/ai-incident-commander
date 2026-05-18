"""
Tool Registry
─────────────
Registers all available tools for the LangGraph workflow.
"""

from typing import Any
from .fetch_logs import fetch_logs_tool
from .fetch_metrics import fetch_metrics_tool
from .deployment_history import deployment_history_tool
from .rollback import rollback_tool
from .restart_service import restart_service_tool

TOOLS = [
    fetch_logs_tool,
    fetch_metrics_tool,
    deployment_history_tool,
    rollback_tool,
    restart_service_tool,
]

TOOL_MAP = {t.name: t for t in TOOLS}
