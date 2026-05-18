"""
Deployment Check Node
─────────────────────
Uses deployment_history_tool to check for recent deployments that might have caused the incident.
"""

from datetime import datetime, timezone

from app.workflow.state import AgentState
from app.tools.deployment_history import deployment_history_tool
from app.models.tool_result import ToolStatus


async def deployment_check_node(state: AgentState) -> dict:
    """Fetch deployment history for affected services."""
    
    all_deployments = []
    tool_calls_history = []
    
    for service in state["affected_services"]:
        start_time = datetime.now(timezone.utc)
        
        try:
            result = await deployment_history_tool.ainvoke({"service_name": service})
            end_time = datetime.now(timezone.utc)
            duration = (end_time - start_time).total_seconds() * 1000
            
            tool_calls_history.append({
                "tool_name": "deployment_history_tool",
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
            
            if "deployments" in result:
                for dep in result["deployments"]:
                    dep["service"] = service # Add service context
                    all_deployments.append(dep)
                
        except Exception as e:
            end_time = datetime.now(timezone.utc)
            duration = (end_time - start_time).total_seconds() * 1000
            
            tool_calls_history.append({
                "tool_name": "deployment_history_tool",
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
                "current_node": "deployment_check",
                "tool_calls": tool_calls_history,
                "active_errors": [{"tool": "deployment_history_tool", "error": str(e)}],
                "failed_node": "deployment_check"
            }
            
    return {
        "current_node": "deployment_check",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "deployment_history": all_deployments,
        "tool_calls": tool_calls_history,
        "retry_count": 0,
        "active_errors": []
    }
