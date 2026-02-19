from fastapi import APIRouter, HTTPException
from pymongo import MongoClient
from bson import ObjectId, errors as bson_errors

router = APIRouter()
client = MongoClient("mongodb://localhost:27017")
user_db = client["userDB"]
customer_col = user_db["customer"]

@router.post("/api/customers/{customer_id}/follow/{brand_id}")
async def follow_brand(customer_id: str, brand_id: str):
    try:
        customer_obj_id = ObjectId(customer_id)
    except bson_errors.InvalidId:
        raise HTTPException(status_code=400, detail="Invalid customer_id")

    customer = customer_col.find_one({"_id": customer_obj_id})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    result = customer_col.update_one(
        {"_id": customer_obj_id},
        {"$addToSet": {"following_brands": brand_id}},
    )
    if result.modified_count == 0:
        return {"message": "Already following"}

    return {"message": f"Brand {brand_id} followed by customer {customer_id}"}

@router.delete("/api/customers/{customer_id}/unfollow/{brand_id}")
async def unfollow_brand(customer_id: str, brand_id: str):
    try:
        customer_obj_id = ObjectId(customer_id)
    except bson_errors.InvalidId:
        raise HTTPException(status_code=400, detail="Invalid customer_id")

    customer = customer_col.find_one({"_id": customer_obj_id})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    result = customer_col.update_one(
        {"_id": customer_obj_id},
        {"$pull": {"following_brands": brand_id}},
    )
    if result.modified_count == 0:
        return {"message": "Not following"}

    return {"message": f"Brand {brand_id} unfollowed by customer {customer_id}"}

@router.get("/api/customers/{customer_id}/is-following/{brand_id}")
async def is_following(customer_id: str, brand_id: str):
    try:
        customer_obj_id = ObjectId(customer_id)
    except bson_errors.InvalidId:
        raise HTTPException(status_code=400, detail="Invalid customer_id")

    customer = customer_col.find_one({"_id": customer_obj_id})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    is_following = brand_id in customer.get("following_brands", [])

    return {"isFollowing": is_following}

@router.get("/api/customers/{customer_id}/following")
async def get_following_brands(customer_id: str):
    try:
        customer_obj_id = ObjectId(customer_id)
    except bson_errors.InvalidId:
        raise HTTPException(status_code=400, detail="Invalid customer_id")

    customer = customer_col.find_one({"_id": customer_obj_id}, {"following_brands": 1})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    following_brands = customer.get("following_brands", [])

    return {"followingBrands": following_brands}
