from pymongo import MongoClient
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# MongoDB connection URI (defaults to localhost if not set)
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = MongoClient(MONGO_URI)

# Use the database named "userDB"
db = client["userDB"]

# Define collections
users = db["customer"]
brands_collection = db["brands"]
designers_collection = db["designers"]
