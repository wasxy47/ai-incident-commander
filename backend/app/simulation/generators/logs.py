"""
Realistic Log Generator
───────────────────────
Generates synthetic but realistic application logs for a given service.
Used to mock the fetch_logs_tool.
"""

import random
from datetime import datetime, timedelta, timezone

LOG_TEMPLATES = {
    "INFO": [
        "Request processed successfully in {ms}ms",
        "Connection established to {target}",
        "Worker process {pid} started",
        "Cache hit for key {key}",
    ],
    "WARN": [
        "High latency detected: {ms}ms",
        "Rate limit approaching for client {client_id}",
        "Memory usage at {percent}%",
        "Connection reset by peer",
    ],
    "ERROR": [
        "Connection timeout to {target} after 5000ms",
        "OutOfMemoryError: Java heap space",
        "NullReferenceException in {module}",
        "Database connection pool exhausted",
        "Failed to parse JSON request body",
    ]
}

def generate_logs(service_name: str, minutes_back: int = 60, anomaly_type: str | None = None) -> list[dict]:
    """
    Generate a list of log entries.
    If anomaly_type is provided (e.g. from injected failures or scenario state),
    the logs will heavily skew towards ERROR and WARN levels.
    """
    now = datetime.now(timezone.utc)
    logs = []
    
    # Base configuration
    num_logs = random.randint(15, 50)
    error_prob = 0.05
    warn_prob = 0.15
    
    if anomaly_type == "db_outage":
        error_prob = 0.60
        warn_prob = 0.30
        LOG_TEMPLATES["ERROR"].append("FATAL: connection to database 'main' failed")
        LOG_TEMPLATES["ERROR"].append("psycopg2.OperationalError: server closed the connection unexpectedly")
    elif anomaly_type == "memory_leak":
        error_prob = 0.40
        warn_prob = 0.50
        LOG_TEMPLATES["WARN"].append("GC pause took {ms}ms")
        LOG_TEMPLATES["ERROR"].append("java.lang.OutOfMemoryError: GC overhead limit exceeded")
    elif anomaly_type == "api_cascade":
        error_prob = 0.70
        LOG_TEMPLATES["ERROR"].append("503 Service Unavailable: upstream request failed")
        
    for _ in range(num_logs):
        # Random timestamp within the window
        delta_minutes = random.uniform(0, minutes_back)
        timestamp = now - timedelta(minutes=delta_minutes)
        
        # Determine log level
        rand = random.random()
        if rand < error_prob:
            level = "ERROR"
        elif rand < error_prob + warn_prob:
            level = "WARN"
        else:
            level = "INFO"
            
        template = random.choice(LOG_TEMPLATES[level])
        
        # Format variables
        message = template.format(
            ms=random.randint(10, 5000),
            target=random.choice(["db-primary", "redis-cache", "auth-api", "billing-svc"]),
            pid=random.randint(1000, 9999),
            key=f"user_session_{random.randint(100,999)}",
            client_id=f"client_{random.randint(10,99)}",
            percent=random.randint(70, 99),
            module=random.choice(["UserController", "PaymentProcessor", "AuthMiddleware"])
        )
        
        logs.append({
            "timestamp": timestamp.isoformat(),
            "level": level,
            "service": service_name,
            "message": message
        })
        
    # Sort chronologically
    logs.sort(key=lambda x: x["timestamp"])
    return logs
