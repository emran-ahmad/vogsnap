"""Designers routes – /api/designers"""

import os
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from apps.api.core.security import hash_password
from packages.database.connection import get_user_db

router = APIRouter(prefix="/api/designers", tags=["Designers"])

LOGO_STORAGE = os.getenv("LOGO_STORAGE_PATH", "static/logos")


@router.post("/register", summary="Register a new designer account")
async def register_designer(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    profile_image: UploadFile = File(...),
):
    db = get_user_db()
    designers_col = db["designers"]

    # 1. Check duplicate
    existing = await designers_col.find_one({"email": email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered.")

    # 2. Persist profile image to disk (swap for S3 in production)
    ext = profile_image.filename.split(".")[-1]
    filename = f"{uuid4()}.{ext}"
    image_path = os.path.join(LOGO_STORAGE, filename)
    os.makedirs(LOGO_STORAGE, exist_ok=True)
    content = await profile_image.read()
    with open(image_path, "wb") as f:
        f.write(content)

    # 3. Insert
    await designers_col.insert_one(
        {
            "name": name,
            "email": email,
            "password": hash_password(password),
            "profile_image_path": image_path,
            "is_verified": False,
        }
    )
    return {"message": "Designer registered successfully."}
