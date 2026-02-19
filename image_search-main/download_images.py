import random
import time
import aiohttp
import asyncio
import logging
from PIL import Image
from io import BytesIO
from pymongo import MongoClient
from bson.binary import Binary
import os
mongo_uri = os.getenv("MONGO_URI")

# Setup logging
logging.basicConfig(filename='download_images.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# MongoDB connection
client = MongoClient(mongo_uri)  # Adjust if needed
db = client['scraperDB']  # Database name
collection = db['products']  # Collection for product info
image_collection = db['product_images']  # Collection for storing images

# User-Agent rotation list
user_agents = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:89.0) Gecko/20100101 Firefox/89.0"
]

# Function to validate image content
def validate_image(image_data):
    try:
        Image.open(BytesIO(image_data))
        return True
    except Exception:
        return False

# Function to download and store image in MongoDB
async def download_image(session, image_url, product_id, retries=3):
    headers = {"User-Agent": random.choice(user_agents)}
    
    # Check if image URL already exists in MongoDB
    if image_collection.find_one({"image_url": image_url}):
        logging.info(f"Image {image_url} already exists in MongoDB, skipping.")
        return None
    
    for i in range(retries):
        try:
            async with session.get(image_url, headers=headers) as response:
                if response.status == 200:
                    image_data = await response.read()
                    if validate_image(image_data):
                        # Store image in MongoDB
                        image_document = {
                            "product_id": product_id,
                            "image_data": Binary(image_data),
                            "image_url": image_url
                        }
                        image_collection.insert_one(image_document)
                        logging.info(f"Stored image {image_url} for product {product_id} in MongoDB")
                        return {"product_id": product_id, "image_url": image_url}
                    else:
                        logging.error(f"Invalid image content for {image_url}")
                        return None
                elif response.status == 429:
                    logging.warning(f"Rate limited for {image_url}, retrying in {2 ** i} seconds")
                    time.sleep(2 ** i)
                else:
                    logging.error(f"Failed to download {image_url}, status code: {response.status}")
                    return None
        except Exception as e:
            logging.error(f"Error downloading image {image_url}: {e}")
            time.sleep(2 ** i)
    return None

# Function to download all images asynchronously
async def download_images():
    async with aiohttp.ClientSession() as session:
        tasks = []
        cursor = collection.find({}, {'_id': 1, 'images': 1})  # Fetch product IDs and images
        for document in cursor:
            product_id = str(document['_id'])
            images = document.get('images', [])
            for image_url in images:
                tasks.append(download_image(session, image_url, product_id))
        results = await asyncio.gather(*tasks)
        return [result for result in results if result is not None]

# Main execution
if __name__ == '__main__':
    try:
        start_time = time.time()
        downloaded_images = asyncio.run(download_images())
        logging.info(f"Successfully stored {len(downloaded_images)} images in MongoDB.")
        print(f"Stored {len(downloaded_images)} images in MongoDB.")
    except Exception as e:
        logging.error(f"Error occurred during the image download process: {e}")
