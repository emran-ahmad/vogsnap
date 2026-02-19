from fastapi import APIRouter, Query
from pymongo import MongoClient
from fastapi.staticfiles import StaticFiles
from urllib.parse import quote
import os
from pathlib import Path

router = APIRouter()

# MongoDB configuration
client = MongoClient("mongodb://localhost:27017/")
db = client["vogsnap_feedDB"]
products_collection = db["products"]

# Image root directory
DESKTOP_IMAGE_PATH = "/Users/imrankhattak/Desktop/images_storage"
BASE_IMAGE_HOST = "http://localhost:8001"

# Create index for pagination optimization
products_collection.create_index([("timestamp", -1)])

# Mount the base image storage directory
router.mount(
    "/",  # serve images directly from root
    StaticFiles(directory=DESKTOP_IMAGE_PATH),
    name="images"
)

@router.get("/products", name="products")
async def get_products(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100)
):
    skip = (page - 1) * limit
    cursor = products_collection.find().sort("timestamp", -1).skip(skip).limit(limit)

    products = []
    for product in cursor:
        if "local_images" in product:
            full_image_paths = product["local_images"]
            image_urls = []

            for full_path in full_image_paths:
                if full_path.startswith(DESKTOP_IMAGE_PATH):
                    # Get relative path: e.g., velvet_ease_chappals/1.jpg
                    relative_path = os.path.relpath(full_path, DESKTOP_IMAGE_PATH)
                    # Build full URL: http://localhost:8001/velvet_ease_chappals/1.jpg
                    image_url = f"{BASE_IMAGE_HOST}/{quote(relative_path)}"
                    image_urls.append(image_url)

            product["local_images"] = image_urls

        # Convert ObjectId to string
        product["_id"] = str(product["_id"])

        # Convert timestamp to ISO format
        if "timestamp" in product:
            product["timestamp"] = product["timestamp"].isoformat()

        products.append(product)

    return {
        "page": page,
        "limit": limit,
        "count": len(products),
        "products": products
    }
