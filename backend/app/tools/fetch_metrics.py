import time
from langchain_core.tools import tool
from app.simulation.generators.metrics import generate_metrics
import asyncio
from app.memory.short_term import get_active_injection

@tool
async def fetch_metrics_tool(service_name: str, metric_type: str = "cpu") -> dict:
    """Fetch recent metrics (cpu, memory, latency) for a service."""
    injection = await get_active_injection("fetch_metrics_tool")
    if injection:
        import random
        if random.random() <= injection["probability"]:
            if injection["failure_type"] == "timeout":
                await asyncio.sleep(5)
                raise Exception("Timeout fetching metrics from Prometheus.")
            elif injection["failure_type"] == "corrupt_data":
                return {"status": "success", "metrics": {"cpu": "NaN", "memory": -100, "error_rate": None}}
                
    await asyncio.sleep(0.3)
    metrics = generate_metrics(service_name)
    return {"status": "success", "metrics": metrics}
