"""FastAPI application entrypoint matching modular router, middleware, and template layout."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.middleware import register_middlewares
from app.routes.router_v1 import router_v1
from app.utils.logging_setup import configure_logging
from app.websocket_manager import ws_manager

settings = get_settings()
configure_logging(debug=settings.DEBUG)

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description=(
        "AI-Powered Hairstyle Recommendation & Barber Appointment Booking REST API "
        "(OpenCV + MediaPipe Face Analysis, Virtual Preview, Single-Shop Scheduling, Razorpay & AWS S3)."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

register_middlewares(app)
app.include_router(router_v1, prefix=settings.API_V1_PREFIX)

if settings.STORAGE_BACKEND.lower() == "local":
    local_dir = Path(settings.LOCAL_STORAGE_DIR)
    local_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/media", StaticFiles(directory=str(local_dir)), name="media")


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str) -> None:
    await ws_manager.connect(user_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(user_id, websocket)


@app.get("/health", tags=["System"])
def health_check() -> dict[str, str]:
    return {"status": "healthy", "service": settings.APP_NAME}
