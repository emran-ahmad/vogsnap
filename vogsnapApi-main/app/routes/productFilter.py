import os
import re
from typing import List

from fastapi import APIRouter, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel
from bson import ObjectId

router = APIRouter()

# ─── MongoDB Client Setup ──────────────────────────────────────────────────────
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = AsyncIOMotorClient(MONGO_URI)
db = client["vogsnap_feedDB"]
collection = db["products"]

# ─── Pydantic Model ────────────────────────────────────────────────────────────
class ProductModel(BaseModel):
    _id: str
    id: str
    title: str
    brand_name: str
    product_url: str
    likes: int
    addToCart: int
    shares: int
    local_images: List[str]
    description: str
    product_category: str
    pricing: dict
    availability: dict
    gender: str

    class Config:
        from_attributes = True

# ─── Helper Serializer ─────────────────────────────────────────────────────────
def serialize_product(product):
    product["_id"] = str(product["_id"])
    product["id"] = product["_id"]
    return product

# ─── Routes ────────────────────────────────────────────────────────────────────

@router.get(
    "/api/products/filter/categories",
    response_model=List[str],
    summary="Get unique product categories",
)
async def get_unique_categories():
    """
    Returns a sorted list of all distinct non-empty product_category values.
    """
    try:
        categories = await collection.distinct("product_category")
        categories = sorted([c for c in categories if c and isinstance(c, str)])
        return categories
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/api/products/filter/{category}",
    response_model=List[ProductModel],
    summary="Get all products in a given category (case-insensitive)",
)
async def get_products_by_category(category: str, page: int = 1, limit: int = 5):
    """
    Returns paginated products whose `product_category` exactly matches the given
    category string (case-insensitive).
    """
    try:
        escaped = re.escape(category)
        regex = {"$regex": f"^{escaped}$", "$options": "i"}
        skip = (page - 1) * limit

        cursor = collection.find({"product_category": regex}).skip(skip).limit(limit)
        products = await cursor.to_list(length=limit)

        if not products:
            raise HTTPException(
                status_code=404,
                detail=f"No products found for category '{category}'"
            )

        return [serialize_product(p) for p in products]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/api/products/gender/{gender}",
    response_model=List[ProductModel],
    summary="Get all products for a specific gender"
)
async def get_products_by_gender(gender: str, page: int = 1, limit: int = 5):
    """
    Returns paginated products that match a given gender (case-insensitive) and orders by the most recent timestamp.
    """
    try:
        cursor = collection.find(
            {"gender": {"$regex": f"^{gender}$", "$options": "i"}}
        ).sort("timestamp", -1)

        skip = (page - 1) * limit
        products = await cursor.skip(skip).limit(limit).to_list(length=limit)

        return [serialize_product(p) for p in products]

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/api/products/new-arrivals",
    response_model=List[ProductModel],
    summary="Get latest products based on timestamp"
)
async def get_new_arrivals():
    """
    Returns products sorted by timestamp (newest first).
    """
    try:
        cursor = collection.find().sort("timestamp", -1)
        products = await cursor.to_list(length=100)
        return [serialize_product(p) for p in products]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/api/products/brand/{brand_name:path}",
    response_model=List[ProductModel],
    summary="Get products by brand name"
)
async def get_products_by_brand(brand_name: str):
    """
    Returns all products for a given brand name (case-insensitive).
    """
    try:
        regex = {"$regex": f"^{re.escape(brand_name)}$", "$options": "i"}
        cursor = collection.find({"brand_name": regex})
        products = await cursor.to_list(length=100)

        if not products:
            raise HTTPException(
                status_code=404,
                detail=f"No products found for brand '{brand_name}'"
            )

        return [serialize_product(p) for p in products]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
