from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId
from typing import Any, Dict, List, Union

router = APIRouter()

# ┌───────────────────────────┐
# │  MongoDB Setup ↓         │
# └───────────────────────────┘
# Connect directly to localhost’s userDB database
client = MongoClient("mongodb://localhost:27017")
db = client["userDB"]
customer_collection = db["customer"]


# ┌───────────────────────────┐
# │  Pydantic Models ↓       │
# └───────────────────────────┘

class ShippingAddress(BaseModel):
    email: str
    phone_number: str
    full_name: str
    address: str
    city: str
    zip_code: str


class AddressRequest(BaseModel):
    uid: str
    shipping_address: ShippingAddress


# ┌───────────────────────────────────────────────────────────┐
# │  Helper: Recursively Convert ObjectId → str              │
# └───────────────────────────────────────────────────────────┘

def convert_objectid_recursive(obj: Any) -> Any:
    """
    Walk through a returned MongoDB document (which may contain ObjectId at any depth)
    and convert each ObjectId to its string representation. Returns a new Python structure.
    """
    if isinstance(obj, ObjectId):
        return str(obj)
    elif isinstance(obj, dict):
        return { key: convert_objectid_recursive(val) for key, val in obj.items() }
    elif isinstance(obj, list):
        return [ convert_objectid_recursive(item) for item in obj ]
    else:
        # primitive types (str, int, datetime, etc.) are left as-is
        return obj


# ┌───────────────────────────────────────────────────────────┐
# │  POST /api/customers/save-customer-address                │
# │  → Accepts { uid, shipping_address } and upserts it.      │
# └───────────────────────────────────────────────────────────┘
@router.post(
    "/api/customers/save-customer-address",
    status_code=status.HTTP_200_OK
)
async def save_customer_address(payload: AddressRequest):
    """
    Upsert the shipping_address sub-document for an existing customer.
    """
    uid = payload.uid

    # 1) Find the existing customer by uid
    existing = customer_collection.find_one({"uid": uid})
    if not existing:
        raise HTTPException(status_code=404, detail="User not found")

    # 2) Update (or insert) the shipping_address field
    customer_collection.update_one(
        {"uid": uid},
        {"$set": {"shipping_address": payload.shipping_address.dict()}}
    )

    # 3) Re-fetch the updated document
    updated_customer = customer_collection.find_one({"uid": uid})
    # 4) Recursively convert any ObjectId inside that document
    sanitized = convert_objectid_recursive(updated_customer)
    return sanitized


# ┌───────────────────────────────────────────────────────────┐
# │  GET /api/customers/{uid}                                │
# │  → Returns the full customer document (including         │
# │    shipping_address if it exists).                       │
# └───────────────────────────────────────────────────────────┘
@router.get(
    "/api/customers/{uid}",
    status_code=status.HTTP_200_OK
)
async def get_customer_by_uid(uid: str):
    """
    Retrieve a customer by UID. 
    If found, return the entire document (including shipping_address).
    """
    user = customer_collection.find_one({"uid": uid})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Convert nested ObjectId → str before returning
    sanitized = convert_objectid_recursive(user)
    return sanitized


# ┌───────────────────────────────────────────────────────────┐
# │  GET /api/customers/get-customer-address?uid={uid}       │
# │  → Returns just the shipping_address sub-document.       │
# └───────────────────────────────────────────────────────────┘
@router.get(
    "/api/customers/get-customer-address",
    status_code=status.HTTP_200_OK
)
async def get_customer_address(uid: str):
    """
    Retrieve only the shipping_address for a given UID.
    """
    user = customer_collection.find_one({"uid": uid})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    shipping_address = user.get("shipping_address")
    if not shipping_address:
        raise HTTPException(status_code=404, detail="Shipping address not found")

    # shipping_address is already a normal dict of primitives
    return shipping_address
