import time
from langchain_core.tools import tool

@tool
def rollback_tool(service_name: str, version: str) -> dict:
    """Rollback a service to a specific previous version."""
    time.sleep(2.5) # Rollbacks take time
    return {"status": "success", "message": f"Successfully rolled back {service_name} to {version}. Health checks passed."}
