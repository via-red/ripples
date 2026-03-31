from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.api import router as api_router
from app.core.config import settings
from app.core.database import init_db
from app.core.neo4j import init_neo4j
from app.core.redis import init_redis


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    print("Starting up...")
    await init_db()
    await init_neo4j()
    await init_redis()

    yield

    # Shutdown
    print("Shutting down...")


app = FastAPI(
    title="Ripples - Event-Driven Intelligent Investment Research Platform",
    description="基于多模态知识图谱政策事件驱动的智能投研平台",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "message": "Welcome to Ripples API",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ripples-backend"}