from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .logger import log
from .database import engine, Base
from .routers import tasks_router, auth_router, health_router
from .middleware import log_requests_middleware

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CollocviumBack API",
    description="To-Do List API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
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

@app.on_event("startup")
def startup():
    log.info("🚀 Application starting up...")

@app.on_event("shutdown")
def shutdown():
    log.info("🛑 Application shutting down...")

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