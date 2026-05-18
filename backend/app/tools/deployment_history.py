import time
from langchain_core.tools import tool
from app.simulation.generators.deployments import generate_deployments
import asyncio
from app.memory.short_term import get_active_injection

@tool
async def deployment_history_tool(service_name: str) -> dict:
    """Fetch recent deployments for a service."""
    injection = await get_active_injection("deployment_history_tool")
    if injection:
        import random
        if random.random() <= injection["probability"]:
            if injection["failure_type"] == "timeout":
                await asyncio.sleep(5)
                raise Exception("GitOps API Unreachable.")
                
    await asyncio.sleep(0.2)
    deployments = generate_deployments(service_name)
    return {"status": "success", "deployments": deployments}
