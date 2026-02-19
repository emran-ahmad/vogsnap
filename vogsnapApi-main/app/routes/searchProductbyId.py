from fastapi import APIRouter, HTTPException
from pymongo import MongoClient
from bson import ObjectId
from fastapi.encoders import jsonable_encoder

router = APIRouter()

mongo_client = MongoClient("mongodb://localhost:27017")
db = mongo_client["vogsnap_feedDB"]
products_coll = db["products"]

@router.get("/api/product/{product_id}")
def get_product(product_id: str):
    try:
        oid = ObjectId(product_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid product_id format")
    
    product = products_coll.find_one({"_id": oid})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # 🔥 FIX: manually convert _id from ObjectId to string
    product["_id"] = str(product["_id"])

    return jsonable_encoder(product)
