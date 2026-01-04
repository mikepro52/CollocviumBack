from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .logger import log
from .database import engine, Base
from .routers import tasks_router, auth_router, health_router
from .middleware import log_requests_middleware
import time

@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("🚀 Application starting up...")
    try:
        Base.metadata.create_all(bind=engine)
        log.info("✅ Database tables created successfully")
    except Exception as e:
        log.error(f"❌ Database error: {e}")
        log.warning("Trying to create new database...")
        try:
            import os
            if os.path.exists("todo.db"):
                backup_name = f"todo_backup_{int(time.time())}.db"
                os.rename("todo.db", backup_name)
                log.info(f"Backup created: {backup_name}")
            # Не пересоздаем engine, используем существующий
            Base.metadata.create_all(bind=engine)
            log.info("✅ New database created successfully")
        except Exception as e2:
            log.critical(f"❌ Failed to create database: {e2}")
    yield
    log.info("🛑 Application shutting down...")

app = FastAPI(
    title="CollocviumBack API",
    description="To-Do List API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request, call_next):
    return await log_requests_middleware(request, call_next)

app.include_router(tasks_router, prefix="/tasks", tags=["tasks"])
app.include_router(auth_router, prefix="/auth", tags=["authentication"])
app.include_router(health_router, prefix="/health", tags=["health"])

@app.get("/")
def read_root():
    log.info("Root endpoint accessed")
    return {
        "message": "Welcome to CollocviumBack API",
        "docs": "/docs",
        "health": "/health"
    }