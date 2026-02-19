from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from bson import ObjectId
import motor.motor_asyncio

router = APIRouter()

# MongoDB setup
client = motor.motor_asyncio.AsyncIOMotorClient("mongodb://localhost:27017")
user_db = client.userDB

class RoleUpdate(BaseModel):
    uid: str
    role: str  # customer, designer, brand

@router.post("/api/users/set-role")
async def set_role(data: RoleUpdate):
    # Map roles to their collections
    role_to_collection = {
        "customer": user_db.customer,
        "designer": user_db.designer,
        "brand": user_db.brands
    }

    # Validate role
    if data.role not in role_to_collection:
        raise HTTPException(status_code=400, detail="Invalid role")

    collection = role_to_collection[data.role]

    # Update the user's role
    result = await collection.update_one(
        {"_id": ObjectId(data.uid)},
        {"$set": {"role": data.role}}
    )

    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="User not found or role unchanged")

    return {"message": "Role updated successfully"}
