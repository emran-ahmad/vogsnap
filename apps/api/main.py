"""
Vogsnap API – main application entry point.

Architecture:
  - Single MongoDB client opened/closed via FastAPI lifespan (no per-request reconnects)
  - All secrets from packages.config.Settings (env vars / .env file)
  - Global exception handlers for consistent error envelopes
  - Clean router organisation per resource domain

Run locally:
    uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000
"""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from fastapi.middleware.cors import CORSMiddleware

from packages.config import get_settings
from packages.database.connection import connect_to_mongo, close_mongo_connection
from apps.api.core.logging import configure_logging
from apps.api.core.errors import register_error_handlers
from apps.api.routes import (
    products_router,
    search_router,
    auth_router,
    phone_auth_router,
    google_auth_router,
    likes_router,
    cart_router,
    address_router,
    follow_router,
    brands_router,
    designers_router,
    users_router,
    recommendations_router,
    filter_router,
    dashboard_router,
)

# ── Configure logging immediately so startup messages use the right format ────
configure_logging()
logger = logging.getLogger(__name__)

settings = get_settings()


# ── Lifespan: single DB connection for the process lifetime ──────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀  Vogsnap API starting up …")
    await connect_to_mongo()
    yield
    await close_mongo_connection()
    logger.info("🛑  Vogsnap API shut down cleanly.")


# ── App factory ───────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "AI-powered fashion e-commerce API.\n\n"
        "Features: visual search (CLIP + FAISS), personalised recommendations, "
        "product feed, cart, likes, auth."
    ),
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── Middleware ────────────────────────────────────────────────────────────────
app.add_middleware(SessionMiddleware, secret_key=settings.SESSION_SECRET)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Error handlers ────────────────────────────────────────────────────────────
register_error_handlers(app)

# ── Static files (served only in local dev; use a CDN / nginx in production) ─
import os
if os.path.isdir(settings.IMAGE_STORAGE_PATH):
    app.mount(
        "/images",
        StaticFiles(directory=settings.IMAGE_STORAGE_PATH),
        name="images",
    )

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(auth_router)
app.include_router(phone_auth_router)
app.include_router(google_auth_router)
app.include_router(products_router)
app.include_router(search_router)
app.include_router(likes_router)
app.include_router(cart_router)
app.include_router(address_router)
app.include_router(follow_router)
app.include_router(brands_router)
app.include_router(designers_router)
app.include_router(users_router)
app.include_router(recommendations_router)
app.include_router(filter_router)
app.include_router(dashboard_router)


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok", "version": settings.APP_VERSION}


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to the Vogsnap API 👗",
        "docs": "/docs",
        "health": "/health",
    }
