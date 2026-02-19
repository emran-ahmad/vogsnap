"""Users routes – /api/users"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from bson import ObjectId

from packages.database.connection import get_user_db

router = APIRouter(tags=["Users"])


class RoleUpdate(BaseModel):
    uid: str
    role: str  # customer | designer | brand


@router.post("/api/users/set-role", summary="Assign a role to a user")
async def set_role(data: RoleUpdate):
    db = get_user_db()
    role_to_collection = {
        "customer": db["customer"],
        "designer": db["designer"],
        "brand": db["brands"],
    }

    if data.role not in role_to_collection:
        raise HTTPException(status_code=400, detail="Invalid role.")

    collection = role_to_collection[data.role]
    result = await collection.update_one(
        {"_id": ObjectId(data.uid)},
        {"$set": {"role": data.role}},
    )

    if result.modified_count == 0:
        raise HTTPException(
            status_code=404, detail="User not found or role unchanged."
        )

    return {"message": "Role updated successfully."}
