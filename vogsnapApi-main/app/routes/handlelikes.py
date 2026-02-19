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

class LikeRequest(BaseModel):
    uid: str
    # Accept "productId" in the incoming JSON as an alias for product_id
    product_id: str = Field(..., alias="productId")

    class Config:
        populate_by_name = True
        # allow sending either {"product_id": "..."} or {"productId": "..."}
        allow_population_by_alias = True

@router.post("/api/customers/likes")
async def add_like(like: LikeRequest):
    logger.info(f"Received like request: {like}")

    customer_col = user_db["customer"]
    product_col = feed_db["products"]

    try:
        product_obj_id = ObjectId(like.product_id)
    except bson_errors.InvalidId:
        logger.error(f"Invalid product_id format: {like.product_id}")
        raise HTTPException(status_code=400, detail="Invalid product_id format.")

    # Check if the like already exists
    existing = customer_col.find_one({
        "uid": like.uid,
        "liked_products": product_obj_id
    })
    if existing:
        logger.warning(f"User {like.uid} already liked product {like.product_id}")
        raise HTTPException(status_code=400, detail="Product already liked.")

    # Add product ID to user's liked products
    logger.info(f"Adding product {like.product_id} to user {like.uid}'s likes.")
    result = customer_col.update_one(
        {"uid": like.uid},
        {"$addToSet": {"liked_products": product_obj_id}},
        upsert=True,
    )
    logger.info(f"Customer update result: {result.raw_result}")

    # Increment product likes
    logger.info(f"Incrementing likes for product {like.product_id}.")
    product_result = product_col.update_one(
        {"_id": product_obj_id},
        {"$inc": {"likes": 1}},
    )
    logger.info(f"Product update result: {product_result.raw_result}")

    return {"message": "Product liked."}

@router.get("/api/customers/{uid}/likes")
async def get_likes(uid: str):
    logger.info(f"Fetching liked products for user: {uid}")
    
    customer_col = user_db["customer"]
    product_col = feed_db["products"]

    customer = customer_col.find_one({"uid": uid})
    if not customer or "liked_products" not in customer:
        logger.info(f"No liked products found for user: {uid}")
        return {"products": []}
   
    liked_ids = customer["liked_products"]
    logger.info(f"User {uid} liked product IDs: {liked_ids}")

    liked_products = list(product_col.find({"_id": {"$in": liked_ids}}))

    # Instead of deleting the _id, let's just convert ObjectId to string
    for product in liked_products:
        product["_id"] = str(product["_id"])  # Convert ObjectId to string and keep it as part of the product

    logger.info(f"Returning {len(liked_products)} liked products for user: {uid}")
    return {"products": liked_products}
