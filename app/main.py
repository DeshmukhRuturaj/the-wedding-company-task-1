from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.utils.database import connect_to_mongo, close_mongo_connection
from app.routers import organization, auth
from app.middleware.auth_middleware import AuthMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Multi-tenant Organization Management Service",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",  # Explicitly enable docs
    redoc_url="/redoc",  # Explicitly enable redoc
    openapi_url="/openapi.json"  # Explicitly enable OpenAPI JSON
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add authentication middleware
app.add_middleware(AuthMiddleware)

# Include routers
app.include_router(organization.router, prefix=settings.API_V1_PREFIX)
app.include_router(auth.router, prefix=settings.API_V1_PREFIX)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Organization Management Service API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    from app.utils.database import db
    mongo_status = "connected" if db.client is not None else "disconnected"
    return {
        "status": "healthy",
        "mongodb": mongo_status,
        "message": "API is running" if mongo_status == "connected" else "API is running but MongoDB is not connected"
    }

