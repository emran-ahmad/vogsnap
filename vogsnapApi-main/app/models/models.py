from pydantic import BaseModel
from motor.motor_asyncio import AsyncIOMotorClient
from config.designerBrandConfig import settings

class User(BaseModel):
    email: str
    password: str

client = AsyncIOMotorClient(settings.MONGODB_URI)
db = client.userDB
brands_col = db.brands
designers_col = db.designers