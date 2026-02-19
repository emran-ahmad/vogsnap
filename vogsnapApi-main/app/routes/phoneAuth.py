# auth_routes.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import random
import firebase_admin
from firebase_admin import auth
from firebase_admin._auth_utils import UserNotFoundError
from database.verification_storage import verification_storage

router = APIRouter(prefix="/api/auth", tags=["auth"])

class SendCodeRequest(BaseModel):
    phoneNumber: str

@router.post("/send-verification-code")
def send_verification_code(req: SendCodeRequest):
    phone = req.phoneNumber.strip()
    code = str(random.randint(100000, 999999))
    verification_storage[phone] = code
    print(f"Sending verification code to {phone}: {code}")
    # TODO: Replace with real SMS service
    return {"message": f"Verification code sent to {phone}"}

class VerifyCodeRequest(BaseModel):
    phoneNumber: str
    code: str

@router.post("/verify-code")
def verify_code(req: VerifyCodeRequest):
    phone = req.phoneNumber.strip()
    stored = verification_storage.get(phone)
    print(f"Stored code for {phone}: {stored}")
    print(f"Input code: {req.code}")

    if not stored:
        raise HTTPException(status_code=400, detail="No code sent or code expired")
    if stored != req.code:
        raise HTTPException(status_code=400, detail="Invalid or expired verification code")

    try:
        user = auth.get_user_by_phone_number(phone)
    except UserNotFoundError:
        try:
            user = auth.create_user(phone_number=phone)
        except Exception as e:
            print(f"Failed to create user: {e}")
            raise HTTPException(status_code=400, detail=f"Firebase error: {str(e)}")

    try:
        token = auth.create_custom_token(user.uid)
        return {"token": token.decode("utf-8")}
    except Exception as e:
        print(f"Failed to create custom token: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate authentication token")
