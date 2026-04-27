"""Main FastAPI application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import router as v1_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("🚀 Starting AI Health Manager API...")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("")
    yield
    # Shutdown
    print("👋 Shutting down...")


app = FastAPI(
    title="AI Health Manager API",
    description="Multi-modal intelligent health management agent system",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(v1_router, prefix="/api")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to AI Health Manager API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/v1/health",
    }
