"""Google Sign-In route – /api/auth/google-auth"""

import logging
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from firebase_admin import auth
from pydantic import BaseModel
from pymongo import MongoClient

from packages.config import get_settings

router = APIRouter(prefix="/api/auth", tags=["Google Auth"])
logger = logging.getLogger(__name__)


class GoogleAuthRequest(BaseModel):
    id_token: str


@router.post("/google-auth", summary="Authenticate with Google ID token")
def google_sign_in(data: GoogleAuthRequest):
    try:
        decoded = auth.verify_id_token(data.id_token)
        uid = decoded.get("uid")
        if not uid:
            raise HTTPException(status_code=401, detail="Invalid Google token.")

        settings = get_settings()
        client = MongoClient(settings.MONGO_URI)
        db = client[settings.MONGO_USER_DB]

        user_data = {
            "_id": uid,
            "email": decoded.get("email", ""),
            "name": decoded.get("name", ""),
            "picture": decoded.get("picture", ""),
            "phone_number": decoded.get("phone_number", ""),
            "email_verified": decoded.get("email_verified", False),
            "auth_method": "Google",
            "last_login": datetime.now(timezone.utc),
        }
        db["customer"].update_one({"_id": uid}, {"$set": user_data}, upsert=True)
        logger.info("Google Sign-In OK  uid=%s", uid)
        return {"message": "Google Sign-In successful.", "user_id": uid}

    except Exception as exc:
        logger.error("Google Sign-In failed: %s", exc)
        raise HTTPException(status_code=401, detail="Invalid Google token.")
