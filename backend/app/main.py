from contextlib import asynccontextmanager
from datetime import datetime, timezone
import logging

from fastapi import Depends, FastAPI, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from sqlalchemy.orm import Session

from app.api import alerts, auth, children, devices, monitoring
from app.api.deps import limiter
from app.core.config import settings
from app.core.database import get_db
from app.core.logging import configure_logging
from app.core.security import decode_access_token, hash_token
from app.models import Device, Parent
from app.websocket.manager import manager

configure_logging(settings.DEBUG)
logger = logging.getLogger("sentinelkid.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(
        "Starting %s (%s) | database_engine=%s | ai_engine_enabled=%s",
        settings.APP_NAME,
        settings.APP_ENV,
        settings.database_engine_name,
        settings.AI_ENGINE_ENABLED,
    )
    yield
    logger.info("Shutting down %s", settings.APP_NAME)


app = FastAPI(
    title="SentinelKid API",
    description="AI-Powered Child Online Safety & Intelligent Parental Monitoring System",
    version="0.4.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

cors_regex = r"(chrome-extension://.*|https://.*\.onrender\.com)" if settings.APP_ENV == "production" else r"chrome-extension://.*"
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_origin_regex=cors_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(children.router)
app.include_router(devices.router)
app.include_router(monitoring.router)
app.include_router(alerts.router)


@app.get("/", tags=["Health"])
def root_info():
    return {
        "app": settings.APP_NAME,
        "status": "running",
        "frontend_url": settings.FRONTEND_URL,
        "docs_url": "/docs",
        "health_url": "/api/health",
    }


@app.get("/api/health", tags=["Health"])
def public_health():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "database_engine": settings.database_engine_name,
        "ai_engine_enabled": settings.AI_ENGINE_ENABLED,
        "simulation_mode_allowed": settings.SIMULATION_MODE_ALLOWED,
        "server_time": datetime.now(timezone.utc).isoformat(),
    }


@app.websocket("/ws/parent")
async def websocket_parent(websocket: WebSocket, token: str = Query(...), db: Session = Depends(get_db)):
    payload = decode_access_token(token)
    if not payload or payload.get("role") != "parent":
        await websocket.close(code=4001)
        return

    parent_id = payload.get("sub")
    parent = db.query(Parent).filter(Parent.id == parent_id, Parent.is_active.is_(True)).first()
    if not parent:
        await websocket.close(code=4001)
        return

    await manager.connect_parent(parent_id, websocket)
    await websocket.send_json({"type": "connected", "role": "parent", "parent_id": parent_id})
    try:
        while True:
            msg = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect_parent(parent_id, websocket)


@app.websocket("/ws/device")
async def websocket_device(websocket: WebSocket, token: str = Query(...), db: Session = Depends(get_db)):
    token_hash = hash_token(token)
    device = db.query(Device).filter(Device.device_token_hash == token_hash, Device.is_paired.is_(True)).first()
    if not device:
        await websocket.close(code=4001)
        return
    child_id = device.child_id

    await manager.connect_child(child_id, websocket)
    await websocket.send_json({"type": "connected", "role": "device", "child_id": child_id})
    try:
        while True:
            msg = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect_child(child_id, websocket)
