"""
Unified JSON response helpers.

Every API route must return one of these shapes so the mobile client
has a consistent envelope to parse.

Schema::

    {
        "success": true | false,
        "message": "...",       (optional)
        "data": { ... }         (optional)
        "error": "...",         (optional, on failure)
    }
"""

from __future__ import annotations

from typing import Any, Optional

from fastapi.responses import JSONResponse


def _envelope(
    *,
    success: bool,
    data: Any = None,
    message: Optional[str] = None,
    error: Optional[str] = None,
    status_code: int = 200,
) -> JSONResponse:
    body: dict = {"success": success}
    if message:
        body["message"] = message
    if data is not None:
        body["data"] = data
    if error:
        body["error"] = error
    return JSONResponse(content=body, status_code=status_code)


# ── Convenience constructors ──────────────────────────────────────────────────

def ok(data: Any = None, message: str = "OK") -> JSONResponse:
    return _envelope(success=True, data=data, message=message, status_code=200)


def created(data: Any = None, message: str = "Created") -> JSONResponse:
    return _envelope(success=True, data=data, message=message, status_code=201)


def not_found(message: str = "Not found") -> JSONResponse:
    return _envelope(success=False, error=message, status_code=404)


def bad_request(message: str = "Bad request") -> JSONResponse:
    return _envelope(success=False, error=message, status_code=400)


def server_error(message: str = "Internal server error") -> JSONResponse:
    return _envelope(success=False, error=message, status_code=500)
