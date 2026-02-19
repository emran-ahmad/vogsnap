"""Cart routes – /api/customers/cart"""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from bson import ObjectId
from bson.errors import InvalidId

from apps.api.repositories import CustomerRepository, ProductRepository
from packages.utils.serializers import serialize_docs

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Cart"])


class CartRequest(BaseModel):
    uid: str
    product_id: str = Field(..., alias="productId")

    model_config = {"populate_by_name": True}


class ClearCartRequest(BaseModel):
    uid: str


@router.post("/api/customers/cart", summary="Add product to cart")
async def add_to_cart(request: CartRequest):
    try:
        oid = ObjectId(request.product_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid product_id format.")

    customer_repo = CustomerRepository()
    existing = await customer_repo.find_one(
        {"uid": request.uid, "cart_products": oid}
    )
    if existing:
        raise HTTPException(status_code=400, detail="Product already in cart.")

    await customer_repo.add_to_cart(request.uid, oid)
    product_repo = ProductRepository()
    await product_repo.increment_cart(request.product_id)
    return {"message": "Product added to cart."}


@router.delete(
    "/api/customers/cart/remove",
    summary="Remove a product from cart",
)
async def remove_from_cart(request: CartRequest):
    try:
        oid = ObjectId(request.product_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid product_id format.")

    customer_repo = CustomerRepository()
    await customer_repo.remove_from_cart(request.uid, oid)
    return {"message": "Product removed from cart."}


@router.delete("/api/customers/{uid}/cart", summary="Clear entire cart")
async def clear_cart(uid: str):
    customer_repo = CustomerRepository()
    await customer_repo.clear_cart(uid)
    return {"message": "Cart cleared."}


@router.get("/api/customers/{uid}/cart", summary="Get user's cart")
async def get_cart(uid: str):
    customer_repo = CustomerRepository()
    product_repo = ProductRepository()

    cart_ids = await customer_repo.get_cart_ids(uid)
    if not cart_ids:
        return {"products": []}

    products = await product_repo.find_many({"_id": {"$in": cart_ids}})
    return {"products": serialize_docs(products)}
