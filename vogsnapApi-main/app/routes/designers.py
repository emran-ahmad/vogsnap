# app/routes/designers.py

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from uuid import uuid4
import os

from database.userDB import designers_collection
from utils.security import hash_password

router = APIRouter(prefix="/api/designers", tags=["Designers"])


@router.post("/register")
async def register_designer(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    profile_image: UploadFile = File(...),
):
    # 1. Check duplicate email
    if designers_collection.find_one({"email": email}):
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2. Save profile image
    ext = profile_image.filename.split(".")[-1]
    image_filename = f"{uuid4()}.{ext}"
    image_path = os.path.join("static", "logos", image_filename)
    os.makedirs(os.path.dirname(image_path), exist_ok=True)

    with open(image_path, "wb") as f:
        content = await profile_image.read()
        f.write(content)

    # 3. Hash password
    hashed_pw = hash_password(password)

    # 4. Insert into MongoDB
    designer_doc = {
        "name": name,
        "email": email,
        "password": hashed_pw,
        "profile_image_path": image_path,
        "is_verified": False,
    }
    designers_collection.insert_one(designer_doc)

    return {"msg": "Designer registered successfully"}
