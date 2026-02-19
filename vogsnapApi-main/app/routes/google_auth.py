from fastapi import APIRouter, HTTPException
from firebase_admin import auth
from pydantic import BaseModel
import logging
from config.firebase_config import auth_client  # Ensure this is correctly configured
from pymongo import MongoClient
from datetime import datetime, timezone

# Initialize Logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize APIRouter
router = APIRouter()

# MongoDB Connection (For storing user data)
client = MongoClient("mongodb://localhost:27017/")
db = client["userDB"]
users_collection = db["customer"]

# Data Model for Google Authentication
class GoogleAuthRequest(BaseModel):
    id_token: str  # Token from Google Sign-In

# Google Sign-In Route
@router.post("/google-auth")
def google_sign_in(data: GoogleAuthRequest):
    try:
        # Verify the ID token with Firebase Admin SDK
        decoded_token = auth.verify_id_token(data.id_token)
        uid = decoded_token.get("uid")
        if not uid:
            logger.error("UID not found in decoded token.")
            raise HTTPException(status_code=401, detail="Invalid Google Token")
        
        email = decoded_token.get("email", "")
        name = decoded_token.get("name", "")
        picture = decoded_token.get("picture", "")
        phone_number = decoded_token.get("phone_number", "")
        email_verified = decoded_token.get("email_verified", False)
 

        # Store all available user data in MongoDB
        user_data = {
            "_id": uid,
            "email": email,
            "name": name,
            "picture": picture,
            "phone_number": phone_number,
            "email_verified": email_verified,
            "auth_method": "Google",
            "created_at": datetime.now(timezone.utc),
            "last_login": datetime.now(timezone.utc)
        }
        # Update or insert user data in MongoDB
        users_collection.update_one({"_id": uid}, {"$set": user_data}, upsert=True)
        logger.info(f"Google Sign-In successful for user {uid}")
        return {"message": "Google Sign-In Successful", "user_id": uid, "email": email}

    except Exception as e:
        logger.error(f"Google Sign-In failed: {e}")
        raise HTTPException(status_code=401, detail="Invalid Google Token")
