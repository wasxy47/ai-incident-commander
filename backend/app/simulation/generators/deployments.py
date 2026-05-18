"""
Deployment History Mocker
─────────────────────────
Generates recent deployment records.
Crucial for scenarios where a bad rollout caused the incident.
"""

import random
from datetime import datetime, timedelta, timezone


def generate_deployments(service_name: str, anomaly_type: str | None = None) -> list[dict]:
    """
    Generate recent deployment history.
    If anomaly is deployment_failure, injects a very recent 'success' rollout 
    that correlates with the incident start time.
    """
    now = datetime.now(timezone.utc)
    deployments = []
    
    # Usually 1 or 2 recent deployments
    num_deps = random.choice([1, 2, 3])
    
    # Old stable deployment
    deployments.append({
        "version": f"v1.{random.randint(1,9)}.{random.randint(0,9)}",
        "status": "success",
        "deployed_at": (now - timedelta(days=random.randint(1, 5))).isoformat(),
        "triggered_by": "ci/cd"
    })
    
    if anomaly_type == "deployment_failure":
        # Bad deployment right before the incident
        deployments.append({
            "version": f"v2.0.{random.randint(0,5)}",
            "status": "success", # Deployed successfully, but causes runtime errors
            "deployed_at": (now - timedelta(minutes=random.randint(5, 15))).isoformat(),
            "triggered_by": "auto-deploy"
        })
    elif num_deps > 1:
        # Just normal recent deployment
        deployments.append({
            "version": f"v1.{random.randint(10,20)}.0",
            "status": "success",
            "deployed_at": (now - timedelta(hours=random.randint(2, 24))).isoformat(),
            "triggered_by": "ci/cd"
        })
        
    # Sort descending by time
    deployments.sort(key=lambda x: x["deployed_at"], reverse=True)
    return deployments
