# routes/brands.py
from typing import List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId

# --- Pydantic schema for output ---
class Brand(BaseModel):
    _id: str
    name: str
    url: Optional[str] = None

# --- MongoDB setup (adjust URI as needed) ---
client = MongoClient("mongodb://localhost:27017")
db = client["userDB"]
brands_col = db["brands"]

router = APIRouter()

@router.get("/api/brands", response_model=List[Brand])
async def get_brands():
    """
    Fetch all brands from the `userDB.brands` collection.
    """
    try:
        docs = brands_col.find()
        brands = [
            Brand(
                _id=str(doc["_id"]),
                name=doc.get("name", ""),
                url=doc.get("url")
            )
            for doc in docs
        ]
        return brands
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching brands: {e}")
