"""
Centralised application settings using Pydantic v2 BaseSettings.

Reads from environment variables in this priority order:
  1. OS environment variables
  2. .env file at project root

Usage:
    from packages.config import get_settings
    settings = get_settings()
    mongo_uri = settings.MONGO_URI
"""

from __future__ import annotations

import secrets
from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────────────────────
    APP_NAME: str = "Vogsnap API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"  # development | staging | production

    # ── Security ──────────────────────────────────────────────────────────────
    JWT_SECRET: str = secrets.token_urlsafe(32)   # override in .env!
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440        # 24 h
    SESSION_SECRET: str = secrets.token_urlsafe(32)

    # ── MongoDB ───────────────────────────────────────────────────────────────
    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_FEED_DB: str = "vogsnap_feedDB"
    MONGO_USER_DB: str = "userDB"
    MONGO_SCRAPER_DB: str = "scraperDB"

    # ── Image serving ────────────────────────────────────────────────────────
    IMAGE_STORAGE_PATH: str = "/data/images_storage"
    IMAGE_HOST: str = "http://localhost:8001"

    # ── FAISS / ML ───────────────────────────────────────────────────────────
    CLIP_FAISS_INDEX_PATH: str = "clip_faiss.index"
    CLIP_PRODUCT_IDS_PATH: str = "product_ids.json"
    CLIP_EMBEDDINGS_PATH: str = "product_embeddings.npy"
    CLIP_MODEL_NAME: str = "openai/clip-vit-base-patch32"

    # ── Email ─────────────────────────────────────────────────────────────────
    EMAIL_USER: str = ""
    EMAIL_PASS: str = ""
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 465

    # ── Firebase ──────────────────────────────────────────────────────────────
    FIREBASE_CREDENTIALS_PATH: str = "config/firebase-adminsdk.json"
    FIREBASE_API_KEY: str = ""
    FIREBASE_AUTH_DOMAIN: str = ""
    FIREBASE_PROJECT_ID: str = ""
    FIREBASE_STORAGE_BUCKET: str = ""
    FIREBASE_MESSAGING_SENDER_ID: str = ""
    FIREBASE_APP_ID: str = ""

    # ── AWS S3 (future asset hosting) ────────────────────────────────────────
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_S3_BUCKET: str = ""
    AWS_REGION: str = "us-east-1"

    # ── CORS ──────────────────────────────────────────────────────────────────
    CORS_ORIGINS: List[str] = [
        "http://localhost:8081",   # Expo dev
        "exp://localhost:8081",
    ]

    # ── Groq (scraper AI) ────────────────────────────────────────────────────
    GROQ_API_KEY: str = ""


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached singleton Settings instance."""
    return Settings()
