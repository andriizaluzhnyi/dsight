"""FastAPI application entry point.

This is the main application file for the FastAPI implementation.
It runs in parallel with Flask (on different port) for gradual migration.
"""
import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from importlib.metadata import version

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import RedirectResponse

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage application lifespan: create and dispose DB engine."""
    yield


_client = os.getenv('CLIENT')
if _client is None:
    logger.warning('CLIENT environment variable is not set')

# Create FastAPI application
app = FastAPI(
    lifespan=lifespan,
    title=f"DSight {_client} API",
    description="Advanced analytics and insights platform with AI-powered data analysis",
    version=version("dsight"),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    swagger_ui_parameters={
        "persistAuthorization": True,
        "defaultModelsExpandDepth": 0,
    }
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add GZip compression
app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    """Root endpoint - redirects to API documentation."""
    return RedirectResponse(url="/docs")
