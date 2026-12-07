from collections import defaultdict
import logging
from typing import Any, Dict, List
from fastapi import WebSocket

logger = logging.getLogger("sentinelkid.websocket")


class ConnectionManager:
    def __init__(self) -> None:
        self.parent_connections: Dict[str, List[WebSocket]] = defaultdict(list)
        self.child_connections: Dict[str, List[WebSocket]] = defaultdict(list)

    async def connect_parent(self, parent_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.parent_connections[parent_id].append(websocket)
        logger.info("Parent WebSocket connected: parent_id=%s total=%d", parent_id, len(self.parent_connections[parent_id]))

    def disconnect_parent(self, parent_id: str, websocket: WebSocket) -> None:
        if websocket in self.parent_connections[parent_id]:
            self.parent_connections[parent_id].remove(websocket)
        if not self.parent_connections[parent_id]:
            self.parent_connections.pop(parent_id, None)
        logger.info("Parent WebSocket disconnected: parent_id=%s", parent_id)

    async def connect_child(self, child_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.child_connections[child_id].append(websocket)
        logger.info("Child/Extension WebSocket connected: child_id=%s", child_id)

    def disconnect_child(self, child_id: str, websocket: WebSocket) -> None:
        if websocket in self.child_connections[child_id]:
            self.child_connections[child_id].remove(websocket)
        if not self.child_connections[child_id]:
            self.child_connections.pop(child_id, None)

    async def send_to_parent(self, parent_id: str, payload: Dict[str, Any]) -> int:
        sockets = list(self.parent_connections.get(parent_id, []))
        delivered = 0
        for ws in sockets:
            try:
                await ws.send_json(payload)
                delivered += 1
            except Exception as exc:
                logger.warning("Failed sending WS message to parent %s: %s", parent_id, exc)
                self.disconnect_parent(parent_id, ws)
        return delivered

    async def send_to_child(self, child_id: str, payload: Dict[str, Any]) -> int:
        sockets = list(self.child_connections.get(child_id, []))
        delivered = 0
        for ws in sockets:
            try:
                await ws.send_json(payload)
                delivered += 1
            except Exception as exc:
                logger.warning("Failed sending WS message to child %s: %s", child_id, exc)
                self.disconnect_child(child_id, ws)
        return delivered

    def has_parent_connection(self, parent_id: str) -> bool:
        return len(self.parent_connections.get(parent_id, [])) > 0

    def total_parent_connections(self) -> int:
        return sum(len(v) for v in self.parent_connections.values())


manager = ConnectionManager()
