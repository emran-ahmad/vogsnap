"""
Visual search route – POST /api/search

Accepts an optional image upload and/or text query.
Delegates all ML work to SearchService (lazy-loaded CLIP + FAISS singleton).
Enriches FAISS results with full product documents from MongoDB.
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from packages.database.connection import get_feed_db
from packages.utils.serializers import build_image_urls, serialize_doc
from packages.config import get_settings
from apps.api.services.search_service import get_search_service

router = APIRouter(prefix="/api", tags=["Search"])


@router.post("/search", summary="AI-powered visual/text product search")
async def search_products(
    text: Optional[str] = Form(None, description="Text query (optional)"),
    image: Optional[UploadFile] = File(None, description="Query image (optional)"),
):
    """
    Multimodal search using OpenAI CLIP + FAISS.

    - Provide **image** only for visual search.
    - Provide **text** only for semantic text search.
    - Provide **both** for combined multimodal search.
    """
    if not text and not image:
        raise HTTPException(
            status_code=400,
            detail="At least one of 'text' or 'image' must be provided.",
        )

    image_bytes = await image.read() if image else None
    service = get_search_service()

    try:
        product_ids = service.search(image_bytes=image_bytes, text=text, top_k=10)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Search failed: {exc}")

    if not product_ids:
        return JSONResponse(content={"results": []})

    # Fetch full product documents from MongoDB
    settings = get_settings()
    db = get_feed_db()
    from bson import ObjectId

    # IDs from FAISS metadata may be ObjectId hex strings
    try:
        object_ids = [ObjectId(pid) for pid in product_ids]
    except Exception:
        object_ids = []

    products = await db["products"].find(
        {"_id": {"$in": object_ids}}
    ).to_list(length=10)

    results = []
    for product in products:
        doc = serialize_doc(product)
        doc["local_images"] = build_image_urls(
            product.get("local_images", []),
            storage_root=settings.IMAGE_STORAGE_PATH,
            image_host=settings.IMAGE_HOST,
        )
        results.append(doc)

    return JSONResponse(content={"results": results})
