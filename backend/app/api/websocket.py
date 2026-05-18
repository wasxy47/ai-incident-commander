"""
WebSocket Connection Manager + Streaming Endpoint
──────────────────────────────────────────────────
Manages persistent WebSocket connections per incident.
Provides broadcast methods for agent trace events.
All agent trace events flow through this manager.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)
router = APIRouter()


class ConnectionManager:
    """
    Manages active WebSocket connections, keyed by incident_id.
    Multiple clients can connect to the same incident stream.
    Thread-safe for single-process async FastAPI.
    """

    def __init__(self) -> None:
        # incident_id (str) → list of active WebSocket connections
        self._connections: dict[str, list[WebSocket]] = {}

    async def connect(self, incident_id: str, websocket: WebSocket) -> None:
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        if incident_id not in self._connections:
            self._connections[incident_id] = []
        self._connections[incident_id].append(websocket)
        logger.info(
            f"WebSocket connected: incident={incident_id} "
            f"total={len(self._connections[incident_id])}"
        )

    def disconnect(self, incident_id: str, websocket: WebSocket) -> None:
        """Remove a disconnected WebSocket from the registry."""
        if incident_id in self._connections:
            self._connections[incident_id].discard(websocket) if hasattr(
                self._connections[incident_id], "discard"
            ) else None
            try:
                self._connections[incident_id].remove(websocket)
            except ValueError:
                pass
            if not self._connections[incident_id]:
                del self._connections[incident_id]
        logger.info(f"WebSocket disconnected: incident={incident_id}")

    async def broadcast(self, incident_id: str, event: dict[str, Any]) -> None:
        """
        Broadcast a JSON event to all clients watching this incident.
        Automatically removes dead connections.
        """
        if incident_id not in self._connections:
            return

        dead: list[WebSocket] = []
        for ws in self._connections[incident_id]:
            try:
                await ws.send_json(event)
            except Exception:
                dead.append(ws)

        for ws in dead:
            self.disconnect(incident_id, ws)

    async def broadcast_all(self, event: dict[str, Any]) -> None:
        """Broadcast a system-level event to ALL connected clients."""
        for incident_id in list(self._connections.keys()):
            await self.broadcast(incident_id, event)

    def active_incident_ids(self) -> list[str]:
        """Returns list of incident_ids with active connections."""
        return list(self._connections.keys())

    def connection_count(self, incident_id: str) -> int:
        return len(self._connections.get(incident_id, []))


# ── Global singleton — imported by workflow nodes for broadcasting ──
manager = ConnectionManager()


# ── Helper: build a standardized WebSocket event dict ─────────────
def build_ws_event(
    event_type: str,
    incident_id: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """Creates a consistent WebSocket event envelope."""
    return {
        "type": event_type,
        "incident_id": incident_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "payload": payload,
    }


# ── WebSocket Route ────────────────────────────────────────────────
@router.websocket("/traces/{incident_id}")
async def websocket_traces(incident_id: str, websocket: WebSocket) -> None:
    """
    WebSocket endpoint for live agent trace streaming.

    Client connects here to receive:
      - node_started / node_completed
      - tool_called / tool_result / tool_failed
      - retry_attempt
      - approval_required
      - state_updated
      - incident_resolved

    Client can send:
      - { "type": "ping" }
      - { "type": "approve_action", "payload": { "decision": "approved" } }
    """
    await manager.connect(incident_id, websocket)

    # Send initial connection acknowledgement
    await websocket.send_json(
        build_ws_event(
            "connected",
            incident_id,
            {"message": f"Subscribed to incident {incident_id}", "status": "ok"},
        )
    )

    try:
        while True:
            # Listen for client messages (heartbeat, approval, etc.)
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
                msg_type = msg.get("type")

                if msg_type == "ping":
                    await websocket.send_json(
                        build_ws_event("pong", incident_id, {"ts": datetime.now(timezone.utc).isoformat()})
                    )

                elif msg_type in ("approve_action", "reject_action"):
                    # Handled by the /workflow/approve endpoint instead.
                    # WebSocket message just confirms the client's intent.
                    await websocket.send_json(
                        build_ws_event(
                            "approval_acknowledged",
                            incident_id,
                            {"decision": msg.get("payload", {}).get("decision")},
                        )
                    )

            except json.JSONDecodeError:
                logger.warning(f"Invalid JSON from WS client for incident {incident_id}")

    except WebSocketDisconnect:
        manager.disconnect(incident_id, websocket)
    except Exception as e:
        logger.error(f"WebSocket error for incident {incident_id}: {e}")
        manager.disconnect(incident_id, websocket)
