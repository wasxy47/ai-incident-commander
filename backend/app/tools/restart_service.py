import time
from langchain_core.tools import tool

@tool
def restart_service_tool(service_name: str) -> dict:
    """Restart a given service."""
    time.sleep(1.5) # Restarts take time
    return {"status": "success", "message": f"Successfully restarted pod for {service_name}. Traffic is routing normally."}
