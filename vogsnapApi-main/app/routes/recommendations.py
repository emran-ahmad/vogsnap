from fastapi import APIRouter, Query
from app.services.recommendation_system.recommend import get_recommendations
from pymongo import MongoClient
from urllib.parse import quote
import os

router = APIRouter()

# MongoDB configuration
client = MongoClient("mongodb://localhost:27017/")
db = client["vogsnap_feedDB"]
product_col = db["products"]

DESKTOP_IMAGE_PATH = "/Users/imrankhattak/Desktop/images_storage"
BASE_IMAGE_HOST = "http://localhost:8001"

def format_product(product: dict) -> dict:
    product["_id"] = str(product.get("_id"))
    if "timestamp" in product and hasattr(product["timestamp"], "isoformat"):
        product["timestamp"] = product["timestamp"].isoformat()
    if "local_images" in product:
        urls = []
        for full_path in product["local_images"]:
            if full_path.startswith(DESKTOP_IMAGE_PATH):
                rel_path = os.path.relpath(full_path, DESKTOP_IMAGE_PATH)
                urls.append(f"{BASE_IMAGE_HOST}/{quote(rel_path)}")
        product["local_images"] = urls
    return product

@router.get("/recommendations/{user_id}")
def recommend(
    user_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=1000),
):
    # 1) Get raw recommendation IDs
    try:
        product_ids = get_recommendations(user_id, top_k=1000)
    except Exception as e:
        # On error, return empty list so client.map still works
        return {
            "page": page,
            "limit": limit,
            "count": 0,
            "total_available": 0,
            "products": [],
            "error": f"Failed to generate recommendations: {e}"
        }

    # Always dedupe
    seen = set()
    unique_ids = []
    for pid in (product_ids or []):
        if pid not in seen:
            seen.add(pid)
            unique_ids.append(pid)
    product_ids = unique_ids

    total = len(product_ids)
    start = (page - 1) * limit
    end = start + limit
    paginated = product_ids[start:end]

    # Cast to int if needed
    try:
        paginated = [int(pid) for pid in paginated]
    except ValueError:
        return {
            "page": page,
            "limit": limit,
            "count": 0,
            "total_available": total,
            "products": [],
            "error": "Invalid product ID type in recommendations."
        }

    # Fetch
    products = list(product_col.find({"id": {"$in": paginated}}))
    # Format & sort only if any
    formatted = [format_product(p) for p in products] if products else []
    sorted_products = sorted(
        formatted, key=lambda p: paginated.index(p.get("id"))
    ) if formatted else []

    return {
        "page": page,
        "limit": limit,
        "count": len(sorted_products),
        "total_available": total,
        "products": sorted_products
    }