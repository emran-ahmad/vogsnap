"""
Global exception handlers registered on the FastAPI app.

Provides consistent error envelopes regardless of which layer raised.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from jose import JWTError
from pymongo.errors import PyMongoError

logger = logging.getLogger(__name__)


def register_error_handlers(app: FastAPI) -> None:
    """Attach all global error handlers to the FastAPI application."""

    # ── 422 Validation ────────────────────────────────────────────────────────
    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        body = await request.body()
        logger.warning(
            "422 Validation error  url=%s  body=%s  detail=%s",
            request.url,
            body.decode(errors="replace"),
            exc.errors(),
        )
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "error": "Validation error",
                "detail": exc.errors(),
            },
        )

    # ── 401 JWT Auth ──────────────────────────────────────────────────────────
    @app.exception_handler(JWTError)
    async def jwt_error_handler(request: Request, exc: JWTError) -> JSONResponse:
        return JSONResponse(
            status_code=401,
            content={"success": False, "error": "Invalid or expired token"},
        )

    # ── 500 MongoDB ───────────────────────────────────────────────────────────
    @app.exception_handler(PyMongoError)
    async def mongo_error_handler(
        request: Request, exc: PyMongoError
    ) -> JSONResponse:
        logger.error("MongoDB error  url=%s  exc=%s", request.url, exc)
        return JSONResponse(
            status_code=503,
            content={
                "success": False,
                "error": "Database unavailable. Please try again later.",
            },
        )

    # ── 500 Catch-all ─────────────────────────────────────────────────────────
    @app.exception_handler(Exception)
    async def generic_error_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        logger.exception("Unhandled exception  url=%s", request.url)
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": "An unexpected error occurred."},
        )
