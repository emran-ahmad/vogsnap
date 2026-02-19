import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from pymongo import MongoClient
from bson import ObjectId, errors as bson_errors

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()
client = MongoClient("mongodb://localhost:27017")
user_db = client["userDB"]
feed_db = client["vogsnap_feedDB"]

class AddToCartRequest(BaseModel):
    uid: str
    product_id: str = Field(..., alias="productId")

    class Config:
        populate_by_name = True
        allow_population_by_alias = True

class RemoveFromCartRequest(BaseModel):
    uid: str
    product_id: str = Field(..., alias="productId")

    class Config:
        populate_by_name = True
        allow_population_by_alias = True

class ClearCartRequest(BaseModel):
    uid: str

@router.post("/api/customers/cart")
async def add_to_cart(request: AddToCartRequest):
    logger.info(f"Received add-to-cart request for user {request.uid}, product {request.product_id}")

    customer_col = user_db["customer"]
    product_col = feed_db["products"]

    try:
        product_obj_id = ObjectId(request.product_id)
    except bson_errors.InvalidId:
        logger.error(f"Invalid product_id format: {request.product_id}")
        raise HTTPException(status_code=400, detail="Invalid product_id format.")

    # Check if the product is already in cart
    existing = customer_col.find_one({
        "uid": request.uid,
        "cart_products": product_obj_id
    })
    if existing:
        logger.warning(f"User {request.uid} already has product {request.product_id} in cart")
        raise HTTPException(status_code=400, detail="Product already in cart.")

    # Add product ID to user's cart products
    logger.info(f"Adding product {request.product_id} to user {request.uid}'s cart.")
    result = customer_col.update_one(
        {"uid": request.uid},
        {"$addToSet": {"cart_products": product_obj_id}},
        upsert=True,
    )
    logger.info(f"Customer cart update result: {result.raw_result}")

    # Increment the addToCart count for the product
    logger.info(f"Incrementing addToCart count for product {request.product_id}.")
    product_update_result = product_col.update_one(
        {"_id": product_obj_id},
        {"$inc": {"addToCart": 1}}
    )
    logger.info(f"Product addToCart count updated, result: {product_update_result.raw_result}")

    # Optionally, return updated cart and product count
    updated_cart = customer_col.find_one({"uid": request.uid}, {"cart_products": 1})
    if updated_cart:
        updated_cart_products = list(feed_db["products"].find({"_id": {"$in": updated_cart["cart_products"]}}))
        for product in updated_cart_products:
            product["_id"] = str(product["_id"])
        return {"message": "Product added to cart.", "cart_products": updated_cart_products}

    return {"message": "Product added to cart."}

@router.get("/api/customers/{uid}/cart")
async def get_cart(uid: str):
    logger.info(f"Fetching cart products for user: {uid}")

    customer_col = user_db["customer"]
    product_col = feed_db["products"]

    customer = customer_col.find_one({"uid": uid})
    if not customer or "cart_products" not in customer:
        logger.info(f"No cart products found for user: {uid}")
        return {"products": []}
    
    cart_ids = customer["cart_products"]
    logger.info(f"User {uid} cart product IDs: {cart_ids}")

    cart_products = list(product_col.find({"_id": {"$in": cart_ids}}))
    if not cart_products:
        logger.info(f"No products found in the cart for user {uid}")
        return {"products": []}

    # Convert _id to string for the response
    for product in cart_products:
        product["_id"] = str(product["_id"])

    logger.info(f"Returning {len(cart_products)} cart products for user: {uid}")
    return {"products": cart_products}

@router.delete("/api/customers/cart")
async def remove_from_cart(request: RemoveFromCartRequest):
    logger.info(f"Received remove-from-cart request for user {request.uid}, product {request.product_id}")

    customer_col = user_db["customer"]
    product_col = feed_db["products"]

    try:
        product_obj_id = ObjectId(request.product_id)
    except bson_errors.InvalidId:
        logger.error(f"Invalid product_id format: {request.product_id}")
        raise HTTPException(status_code=400, detail="Invalid product_id format.")

    # Check if the product is in the user's cart
    customer = customer_col.find_one({"uid": request.uid})
    if not customer or "cart_products" not in customer or product_obj_id not in customer["cart_products"]:
        logger.warning(f"Product {request.product_id} not found in user {request.uid}'s cart.")
        raise HTTPException(status_code=404, detail="Product not found in cart.")

    # Remove the product from the cart
    logger.info(f"Removing product {request.product_id} from user {request.uid}'s cart.")
    result = customer_col.update_one(
        {"uid": request.uid},
        {"$pull": {"cart_products": product_obj_id}},
    )
    logger.info(f"Customer cart update result: {result.raw_result}")

    # Decrement the addToCart count for the product
    logger.info(f"Decrementing addToCart count for product {request.product_id}.")
    product_update_result = product_col.update_one(
        {"_id": product_obj_id},
        {"$inc": {"addToCart": -1}}
    )
    logger.info(f"Product addToCart count updated, result: {product_update_result.raw_result}")

    # Optionally, return updated cart and product count
    updated_cart = customer_col.find_one({"uid": request.uid}, {"cart_products": 1})
    if updated_cart:
        updated_cart_products = list(feed_db["products"].find({"_id": {"$in": updated_cart["cart_products"]}}))
        for product in updated_cart_products:
            product["_id"] = str(product["_id"])
        return {"message": "Product removed from cart.", "cart_products": updated_cart_products}

    return {"message": "Product removed from cart."}

