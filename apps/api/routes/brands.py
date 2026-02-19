"""Brands routes – /api/brands"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from packages.database.connection import get_user_db

router = APIRouter(tags=["Brands"])


class BrandOut(BaseModel):
    id: str
    name: str
    url: Optional[str] = None
    logo: Optional[str] = None


@router.get("/api/brands", response_model=List[BrandOut], summary="List all brands")
async def get_brands():
    db = get_user_db()
    try:
        docs = await db["brands"].find().to_list(length=1000)
        return [
            BrandOut(
                id=str(doc["_id"]),
                name=doc.get("name", ""),
                url=doc.get("url"),
                logo=doc.get("logo"),
            )
            for doc in docs
        ]
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error fetching brands: {exc}")
