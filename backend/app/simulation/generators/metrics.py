"""
Dynamic Metrics Spiker
──────────────────────
Generates realistic telemetry data (CPU, Memory, Latency, Error Rate).
"""

import random


def generate_metrics(service_name: str, anomaly_type: str | None = None) -> dict:
    """
    Generate current metrics snapshot for a service.
    Adjusts values based on the active scenario/anomaly.
    """
    
    # Baseline normal metrics
    cpu = random.uniform(20.0, 45.0)
    memory = random.uniform(30.0, 55.0)
    latency_ms = random.uniform(15.0, 40.0)
    error_rate = random.uniform(0.01, 0.1)
    
    # Apply anomalies
    if anomaly_type == "cpu_spike":
        cpu = random.uniform(95.0, 100.0)
        latency_ms *= 5
    elif anomaly_type == "memory_leak":
        memory = random.uniform(92.0, 99.0)
        cpu = random.uniform(60.0, 85.0) # GC thrashing
        latency_ms *= 3
    elif anomaly_type == "db_outage" or anomaly_type == "api_cascade":
        error_rate = random.uniform(45.0, 95.0) # Massive error spike
        latency_ms = random.uniform(2000.0, 5000.0) # Timeouts
        cpu = random.uniform(5.0, 15.0) # Idling waiting for IO
        
    return {
        "service": service_name,
        "cpu_percent": round(cpu, 1),
        "memory_percent": round(memory, 1),
        "latency_p99_ms": round(latency_ms, 1),
        "error_rate_percent": round(error_rate, 2)
    }
