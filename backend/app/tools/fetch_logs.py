import time
from langchain_core.tools import tool
from app.simulation.generators.logs import generate_logs
import asyncio
from app.memory.short_term import get_active_injection

@tool
async def fetch_logs_tool(service_name: str, minutes_back: int = 60) -> dict:
    """Fetch logs for a given service."""
    # Check for active failure injections on this tool
    injection = await get_active_injection("fetch_logs_tool")
    if injection:
        import random
        if random.random() <= injection["probability"]:
            if injection["failure_type"] == "timeout":
                await asyncio.sleep(5)
                raise Exception("Tool Execution Timeout: Connection to log aggregator dropped.")
            elif injection["failure_type"] == "unavailable":
                raise Exception("Service Unavailable: 503 Log Aggregator API Offline")
                
    await asyncio.sleep(0.5) # Simulate network delay
    logs = generate_logs(service_name, minutes_back)
    return {"status": "success", "logs": logs}
