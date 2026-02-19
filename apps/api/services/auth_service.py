"""
Authentication service – business logic for email/password auth flow.

Responsibilities:
  - Validate credentials
  - Create / verify JWT tokens
  - Manage email verification codes (in-memory store, replace w/ Redis in prod)
  - Persist users to MongoDB via database layer
"""

from __future__ import annotations

import datetime
import random
import string
import uuid
from typing import Any, Dict, Optional

from fastapi import HTTPException
from packages.database.connection import get_user_db
from packages.utils.serializers import objectid_to_str
from apps.api.core.security import hash_password, verify_password, create_access_token

# ── In-memory verification store (swap for Redis in production) ───────────────
_pending: Dict[str, Dict[str, Any]] = {}


def _gen_code(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))


class AuthService:

    def __init__(self) -> None:
        self._db = get_user_db()

    @property
    def _users(self):
        return self._db["customer"]

    # ── Registration flow ─────────────────────────────────────────────────────

    async def initiate_registration(
        self,
        *,
        name: str,
        email: str,
        password: str,
    ) -> str:
        """
        Hash password, generate verification code, park in pending store.
        Returns the 6-digit code (caller should email it).
        """
        existing = await self._users.find_one({"email": email})
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered.")

        code = _gen_code()
        _pending[email] = {
            "code": code,
            "password": hash_password(password),
            "name": name,
        }
        return code

    async def complete_registration(
        self,
        *,
        email: str,
        code: str,
        photo_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Verify code and create the user document in MongoDB.
        Returns the newly created user doc.
        """
        record = _pending.get(email)
        if not record:
            raise HTTPException(
                status_code=404, detail="No pending registration for this email."
            )
        if record["code"] != code:
            raise HTTPException(status_code=400, detail="Invalid verification code.")

        doc = {
            "name": record["name"],
            "email": email,
            "password": record["password"],
            "is_verified": True,
            "created_at": datetime.datetime.utcnow(),
            "photoURL": photo_id,
        }
        result = await self._users.insert_one(doc)
        _pending.pop(email, None)

        doc["_id"] = str(result.inserted_id)
        return doc

    # ── Sign-in ───────────────────────────────────────────────────────────────

    async def sign_in(self, *, email: str, password: str) -> Dict[str, Any]:
        """Validate credentials and return JWT + user payload."""
        db_user = await self._users.find_one({"email": email})
        if not db_user or not verify_password(password, db_user["password"]):
            raise HTTPException(status_code=400, detail="Invalid credentials.")
        if not db_user.get("is_verified"):
            raise HTTPException(status_code=403, detail="Email not verified.")

        token = create_access_token({"sub": email})
        return {
            "token": token,
            "user": {
                "_id": str(db_user["_id"]),
                "name": db_user["name"],
                "email": db_user["email"],
                "is_verified": db_user["is_verified"],
                "photoURL": db_user.get("photoURL"),
            },
        }

    # ── Profile helpers ───────────────────────────────────────────────────────

    async def get_profile(self, email: str) -> Dict[str, Any]:
        doc = await self._users.find_one({"email": email})
        if not doc:
            raise HTTPException(status_code=404, detail="User not found.")
        return {
            "_id": str(doc["_id"]),
            "name": doc["name"],
            "email": doc["email"],
            "is_verified": doc["is_verified"],
            "photoURL": doc.get("photoURL"),
        }

    async def update_name(self, email: str, name: str) -> Dict[str, Any]:
        await self._users.update_one({"email": email}, {"$set": {"name": name}})
        return await self.get_profile(email)

    async def update_photo(self, email: str, photo_url: str) -> Dict[str, Any]:
        await self._users.update_one(
            {"email": email}, {"$set": {"photoURL": photo_url}}
        )
        return await self.get_profile(email)
