"""Phone number OTP auth routes – /api/auth/phone"""

import random
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from firebase_admin import auth
from firebase_admin._auth_utils import UserNotFoundError

router = APIRouter(prefix="/api/auth", tags=["Phone Auth"])

# In-memory OTP store (replace with Redis in production)
_verification_store: dict[str, str] = {}


class SendCodeRequest(BaseModel):
    phoneNumber: str


class VerifyCodeRequest(BaseModel):
    phoneNumber: str
    code: str


@router.post("/send-verification-code", summary="Send OTP to phone number")
def send_verification_code(req: SendCodeRequest):
    phone = req.phoneNumber.strip()
    code = str(random.randint(100000, 999999))
    _verification_store[phone] = code
    # TODO: Integrate a real SMS provider (Twilio, Africa's Talking, etc.)
    return {"message": f"Verification code sent to {phone}"}


@router.post("/verify-code", summary="Verify phone OTP and get Firebase token")
def verify_code(req: VerifyCodeRequest):
    phone = req.phoneNumber.strip()
    stored = _verification_store.get(phone)
    if not stored:
        raise HTTPException(status_code=400, detail="No code sent or code expired.")
    if stored != req.code:
        raise HTTPException(status_code=400, detail="Invalid verification code.")

    try:
        user = auth.get_user_by_phone_number(phone)
    except UserNotFoundError:
        user = auth.create_user(phone_number=phone)

    token = auth.create_custom_token(user.uid)
    _verification_store.pop(phone, None)
    return {"token": token.decode("utf-8")}
