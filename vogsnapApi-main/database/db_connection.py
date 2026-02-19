import os
import logging
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure

# Load environment variables from .env file
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Ensure MONGO_URI is set
mongo_uri = os.getenv("MONGO_URI")
if not mongo_uri:
    raise ValueError("❌ ERROR: MONGO_URI is not set in the .env file!")

# Singleton pattern to avoid multiple connections
_client = None

async def get_database(db_name="scraperDB"):
    """Returns an async MongoDB database connection."""
    global _client

    if _client is None:
        try:
            _client = AsyncIOMotorClient(mongo_uri, serverSelectionTimeoutMS=5000)
            # Test the connection
            await _client.admin.command("ping")
            logging.info("✅ MongoDB connection successful!")
        except ConnectionFailure as e:
            logging.error("❌ MongoDB connection failed: %s", e)
            raise
        except Exception as e:
            logging.error("❌ Unexpected error: %s", e)
            raise

    return _client[db_name]

# Example usage (Async)
if __name__ == "__main__":
    import asyncio

    async def main():
        db = await get_database()  # Connect to scraperDB
        logging.info("✅ Database selected: %s", db.name)

    asyncio.run(main())  # Run the async main function
