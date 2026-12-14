import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI,WebSocket,WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.database.database import init_db
from app.routes import chat,email,tasks
from app.websocket.manager import manager
from app.workers.email_monitor import monitor_loop
s=get_settings()
@asynccontextmanager
async def lifespan(app):
    init_db()
    worker=asyncio.create_task(monitor_loop())
    yield
    worker.cancel()
    try: await worker
    except asyncio.CancelledError: pass
app=FastAPI(title="Proactive Personal AI Assistant",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=[s.frontend_origin],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
app.include_router(chat.router); app.include_router(email.router); app.include_router(tasks.router)
@app.get("/")
def root(): return {"name":"Proactive Personal AI Assistant","status":"running","docs":"/docs"}
@app.get("/api/monitoring/status")
def monitoring_status(): return {"mode":"history polling","interval_seconds":s.gmail_poll_seconds}
@app.websocket("/ws/notifications")
async def ws(websocket:WebSocket):
    await manager.connect(websocket)
    try:
        while True: await websocket.receive_text()
    except WebSocketDisconnect: manager.disconnect(websocket)
