"""
Singleton async MongoDB client using Motor.

Design goals:
  - One client for the entire process lifetime (no per-request reconnects)
  - Clean startup / shutdown via FastAPI lifespan context manager
  - All connection strings come from packages.config – never hardcoded

Usage from FastAPI main.py:
    from contextlib import asynccontextmanager
    from packages.database.connection import connect_to_mongo, close_mongo_connection

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        await connect_to_mongo()
        yield
        await close_mongo_connection()

    app = FastAPI(lifespan=lifespan)
"""

from __future__ import annotations

import logging
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import ConnectionFailure

logger = logging.getLogger(__name__)

# ── Module-level singleton ────────────────────────────────────────────────────
_client: Optional[AsyncIOMotorClient] = None


async def connect_to_mongo() -> None:
    """
    Initialise the Motor client and verify connectivity.
    Called once during FastAPI startup (lifespan).
    """
    global _client

    # Import here to avoid circular deps at module load time
    from packages.config import get_settings
    settings = get_settings()

    if _client is not None:
        return  # already connected

    try:
        _client = AsyncIOMotorClient(
            settings.MONGO_URI,
            serverSelectionTimeoutMS=5_000,
            maxPoolSize=50,
        )
        # Verify connectivity
        await _client.admin.command("ping")
        logger.info("✅  MongoDB connected  →  %s", settings.MONGO_URI)
    except ConnectionFailure as exc:
        logger.error("❌  MongoDB connection failed: %s", exc)
        raise


async def close_mongo_connection() -> None:
    """
    Gracefully close the Motor client.
    Called once during FastAPI shutdown (lifespan).
    """
    global _client
    if _client is not None:
        _client.close()
        _client = None
        logger.info("🔌  MongoDB connection closed")


def _get_client() -> AsyncIOMotorClient:
    if _client is None:
        raise RuntimeError(
            "MongoDB client not initialised. "
            "Call connect_to_mongo() during application startup."
        )
    return _client


# ── Database accessors ────────────────────────────────────────────────────────

def get_feed_db() -> AsyncIOMotorDatabase:
    """Return the product-feed database (vogsnap_feedDB)."""
    from packages.config import get_settings
    return _get_client()[get_settings().MONGO_FEED_DB]


def get_user_db() -> AsyncIOMotorDatabase:
    """Return the user/auth database (userDB)."""
    from packages.config import get_settings
    return _get_client()[get_settings().MONGO_USER_DB]


def get_scraper_db() -> AsyncIOMotorDatabase:
    """Return the scraper database (scraperDB)."""
    from packages.config import get_settings
    return _get_client()[get_settings().MONGO_SCRAPER_DB]


def get_db(db_name: str) -> AsyncIOMotorDatabase:
    """Return an arbitrary database by name."""
    return _get_client()[db_name]
