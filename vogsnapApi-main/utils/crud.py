from bson import ObjectId
from app.models import brands_col, designers_col
from .auth import hash_password

async def create_brand(brand_data: dict, logo_path: str):
    doc = {**brand_data, "logo": logo_path, "is_verified": False}
    res = await brands_col.insert_one(doc)
    doc["id"] = str(res.inserted_id)
    return doc

async def create_designer(designer_data: dict, logo_path: str):
    # hash password
    designer_data["password"] = hash_password(designer_data.pop("password"))
    designer_data.pop("confirm_password")
    doc = {**designer_data, "logo": logo_path, "is_verified": False}
    res = await designers_col.insert_one(doc)
    user = {**doc, "id": str(res.inserted_id)}
    return user
