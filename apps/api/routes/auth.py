"""
Auth routes – email/password signup, sign-in, profile management.

Prefix  : /api/auth
Tag     : Authentication
"""

from __future__ import annotations

import uuid
from typing import Optional

import gridfs
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import StreamingResponse
from jose import JWTError
from pymongo import MongoClient

from apps.api.core.security import decode_access_token, create_access_token
from apps.api.services.auth_service import AuthService
from packages.config import get_settings
from packages.utils.email import send_verification_email

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


# ── Dependency: resolve current user from Bearer token ───────────────────────

async def get_current_user(request: Request) -> dict:
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token.")
    token = auth_header.split(" ", 1)[1]
    try:
        payload = decode_access_token(token)
        email: Optional[str] = payload.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid token payload.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token decode failed.")

    service = AuthService()
    return await service.get_profile(email)


# ── Routes ────────────────────────────────────────────────────────────────────

@router.post("/send-code", summary="Initiate email registration")
async def send_code(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
):
    service = AuthService()
    code = await service.initiate_registration(name=name, email=email, password=password)
    send_verification_email(email, code)
    return {"message": "Verification code sent to email."}


@router.post("/verify-email", summary="Verify code and create account")
async def verify_email(email: str = Form(...), code: str = Form(...)):
    service = AuthService()
    user = await service.complete_registration(email=email, code=code)
    return {"message": "Email verified and user registered.", "user": user}


@router.post("/signin", summary="Sign in with email + password")
async def signin(email: str = Form(...), password: str = Form(...)):
    service = AuthService()
    return await service.sign_in(email=email, password=password)


@router.get("/me", summary="Get current user profile")
async def get_profile(current_user: dict = Depends(get_current_user)):
    return current_user


@router.put("/update-name", summary="Update display name")
async def update_name(
    name: str,
    current_user: dict = Depends(get_current_user),
):
    service = AuthService()
    updated = await service.update_name(current_user["email"], name)
    return {"message": "Name updated.", "user": updated}


@router.put("/update-photo", summary="Update profile photo URL")
async def update_photo(
    photo_url: str,
    current_user: dict = Depends(get_current_user),
):
    service = AuthService()
    updated = await service.update_photo(current_user["email"], photo_url)
    return {"message": "Photo updated.", "user": updated}
