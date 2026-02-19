from fastapi import APIRouter, HTTPException
from bson import ObjectId
import logging
from pymongo import MongoClient
client = MongoClient("mongodb://localhost:27017")
user_db = client["userDB"]
feed_db = client["vogsnap_feedDB"]

router = APIRouter()
logger = logging.getLogger(__name__)

@router.delete("/api/customers/{uid}/likes/{product_id}")
async def unlike_product(uid: str, product_id: str):
      
    customer_col = user_db["customer"]

    customer = customer_col.find_one({"uid": uid})
    if not customer:
        raise HTTPException(status_code=404, detail="User not found")

    product_oid = ObjectId(product_id)
    if product_oid not in customer.get("liked_products", []):
        raise HTTPException(status_code=400, detail="Product not liked yet")

    # Remove from liked_products
    customer_col.update_one(
        {"uid": uid},
        {"$pull": {"liked_products": product_oid}}
    )

    logger.info(f"User {uid} unliked product {product_id}")
    return True
