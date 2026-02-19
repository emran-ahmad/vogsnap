import os
import logging
from dotenv import load_dotenv
from pymongo import MongoClient, errors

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

def get_database(db_name="scraperDB"):
    """Returns a MongoDB database connection."""
    global _client

    if _client is None:
        try:
            _client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
            _client.admin.command("ping")  # Check if the server is reachable
            logging.info("✅ MongoDB connection successful!")
        except errors.ConnectionFailure as e:
            logging.error("❌ MongoDB connection failed: %s", e)
            raise
        except Exception as e:
            logging.error("❌ Unexpected error: %s", e)
            raise

    return _client[db_name]

# Example usage
if __name__ == "__main__":
    db = get_database()  # Connect to scraperDB
    logging.info("✅ Database selected: %s", db.name)
