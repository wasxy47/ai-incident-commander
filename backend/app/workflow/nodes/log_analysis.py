"""
Log Analysis Node
─────────────────
Uses fetch_logs_tool to gather logs for affected services.
"""

import json
from datetime import datetime, timezone

from app.workflow.state import AgentState
from app.tools.fetch_logs import fetch_logs_tool
from app.models.tool_result import ToolStatus


async def log_analysis_node(state: AgentState) -> dict:
    """Fetch logs for all affected services."""
    
    all_logs = []
    tool_calls_history = []
    
    for service in state["affected_services"]:
        # Invoke the tool
        # In a real LangGraph setup with ToolNode, the graph handles tool execution.
        # But here we are manually invoking tools inside nodes for explicit control and failure injection tracking.
        start_time = datetime.now(timezone.utc)
        
        try:
            # We must await if the tool is async, but LangChain tools can be invoked synchronously if they are sync.
            # Our stub is sync, but let's use invoke.
            result = await fetch_logs_tool.ainvoke({"service_name": service})
            end_time = datetime.now(timezone.utc)
            duration = (end_time - start_time).total_seconds() * 1000
            
            tool_calls_history.append({
                "tool_name": "fetch_logs_tool",
                "attempt": state["retry_count"] + 1,
                "status": ToolStatus.SUCCESS.value,
                "started_at": start_time.isoformat(),
                "completed_at": end_time.isoformat(),
                "duration_ms": duration,
                "input": {"service_name": service},
                "output": result,
                "error": None,
                "injected_failure": False
            })
            
            if "logs" in result:
                all_logs.extend(result["logs"])
                
        except Exception as e:
            # Error handling logic will be processed by error_handler node
            end_time = datetime.now(timezone.utc)
            duration = (end_time - start_time).total_seconds() * 1000
            
            tool_calls_history.append({
                "tool_name": "fetch_logs_tool",
                "attempt": state["retry_count"] + 1,
                "status": ToolStatus.FAILED.value,
                "started_at": start_time.isoformat(),
                "completed_at": end_time.isoformat(),
                "duration_ms": duration,
                "input": {"service_name": service},
                "output": None,
                "error": str(e),
                "injected_failure": False
            })
            
            return {
                "current_node": "log_analysis",
                "tool_calls": tool_calls_history,
                "active_errors": [{"tool": "fetch_logs_tool", "error": str(e)}],
                "failed_node": "log_analysis"
            }
            
    return {
        "current_node": "log_analysis",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "logs": all_logs,
        "tool_calls": tool_calls_history,
        "retry_count": 0, # Reset retry count on success
        "active_errors": [] # Clear errors
    }
