from pydantic import BaseModel, EmailStr, HttpUrl, validator
from typing import Optional

class BrandCreate(BaseModel):
    name: str
    email: EmailStr
    contact: str
    website: Optional[HttpUrl] = None

class DesignerCreate(BaseModel):
    name: str
    email: EmailStr
    contact: str
    website: Optional[HttpUrl] = None
    password: str
    confirm_password: str

    @validator("confirm_password")
    def passwords_match(cls, v, values):
        if "password" in values and v != values["password"]:
            raise ValueError("Passwords do not match")
        return v

class UserOut(BaseModel):
    id: str
    name: str
    email: EmailStr
    contact: str
    website: Optional[HttpUrl] = None
    photoURL: Optional[str] = None
    is_verified: bool = False
