"""
Error Handler Node
──────────────────
Manages tool execution failures, applies exponential backoff,
and determines if the workflow should retry or fail permanently.
"""

import asyncio
from datetime import datetime, timezone

from app.workflow.state import AgentState


async def error_handler_node(state: AgentState) -> dict:
    """Handle errors and apply retry backoff logic."""
    
    current_retries = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 3)
    
    if current_retries >= max_retries:
        # Permanent failure
        return {
            "current_node": "error_handler",
            "workflow_status": "failed",
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "resolution_summary": f"Workflow failed permanently after {max_retries} retries at node {state.get('failed_node')}"
        }
        
    # Calculate backoff and wait
    backoff = state.get("retry_backoff_seconds", 2.0) * (2 ** current_retries)
    await asyncio.sleep(backoff)
    
    return {
        "current_node": "error_handler",
        "retry_count": current_retries + 1,
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
