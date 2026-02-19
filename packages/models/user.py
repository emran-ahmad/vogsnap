"""Shared User domain models."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, EmailStr


class ShippingAddress(BaseModel):
    email: str
    phone_number: str
    full_name: str
    address: str
    city: str
    zip_code: str


class User(BaseModel):
    """Internal user document (never sent to client)."""

    email: str
    name: str
    password: str
    is_verified: bool = False
    photoURL: Optional[str] = None


class UserOut(BaseModel):
    """Safe user representation returned to the client."""

    _id: str
    name: str
    email: str
    is_verified: bool
    photoURL: Optional[str] = None
