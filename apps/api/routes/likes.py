"""
Likes routes – /api/customers/likes

Handles product liking and unliking.
"""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from bson import ObjectId
from bson.errors import InvalidId

from apps.api.repositories import CustomerRepository, ProductRepository
from packages.utils.serializers import serialize_docs

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Likes"])


class LikeRequest(BaseModel):
    uid: str
    product_id: str = Field(..., alias="productId")

    model_config = {"populate_by_name": True}


@router.post("/api/customers/likes", summary="Like a product")
async def add_like(like: LikeRequest):
    try:
        oid = ObjectId(like.product_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid product_id format.")

    customer_repo = CustomerRepository()
    product_repo = ProductRepository()

    existing = await customer_repo.find_one(
        {"uid": like.uid, "liked_products": oid}
    )
    if existing:
        raise HTTPException(status_code=400, detail="Product already liked.")

    await customer_repo.add_like(like.uid, oid)
    await product_repo.increment_likes(like.product_id)
    return {"message": "Product liked."}


@router.delete(
    "/api/customers/{uid}/likes/{product_id}",
    summary="Unlike a product",
)
async def unlike_product(uid: str, product_id: str):
    try:
        oid = ObjectId(product_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid product_id format.")

    customer_repo = CustomerRepository()
    product_repo = ProductRepository()

    customer = await customer_repo.get_by_uid(uid)
    if not customer:
        raise HTTPException(status_code=404, detail="User not found.")
    if oid not in customer.get("liked_products", []):
        raise HTTPException(status_code=400, detail="Product not liked yet.")

    await customer_repo.remove_like(uid, oid)
    await product_repo.decrement_likes(product_id)
    return {"message": "Product unliked."}


@router.get("/api/customers/{uid}/likes", summary="Get user's liked products")
async def get_likes(uid: str):
    customer_repo = CustomerRepository()
    product_repo = ProductRepository()

    liked_ids = await customer_repo.get_liked_ids(uid)
    if not liked_ids:
        return {"products": []}

    products = await product_repo.find_many({"_id": {"$in": liked_ids}})
    return {"products": serialize_docs(products)}
