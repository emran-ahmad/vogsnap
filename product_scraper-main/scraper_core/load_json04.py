from datetime import datetime, timezone
import sys
import os
import json
import logging
import shutil
from concurrent.futures import ThreadPoolExecutor
from pymongo import InsertOne, errors

# Add project path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.db_connection import get_database  # Import existing MongoDB connection

# Database setup
db = get_database()
collection = db["products"]
sitemap_collection = db["sitemape_urls"]  # Collection for updating status

# Folder paths
folder_path = "./products_json"
backup_folder = "./processed_json"
invalid_folder = "./invalid_format"

# Ensure necessary folders exist
os.makedirs(backup_folder, exist_ok=True)
os.makedirs(invalid_folder, exist_ok=True)

# Configure logging
logging.basicConfig(
    filename="processing.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

BATCH_SIZE = 1000  # Batch insert size for better MongoDB performance
updated_sitemap_count = 0  # Counter for updated URLs


def clean_json(data):
    """Recursively remove empty fields from JSON, ensuring fully empty structures are removed."""
    if isinstance(data, dict):
        return {k: clean_json(v) for k, v in data.items() if v not in ["", None, [], {}]}
    elif isinstance(data, list):
        return [clean_json(v) for v in data if v not in ["", None, [], {}]]
    return data


def update_status_in_sitemap(url):
    """Update the status of the URL in the sitemape_urls collection."""
    global updated_sitemap_count  # Use the global counter
    if not url:
        logging.warning("⚠️ Skipping status update: URL is missing")
        return

    result = sitemap_collection.update_one({"url": url}, {"$set": {"status": "processed"}})
    
    if result.matched_count == 0:
        logging.warning(f"⚠️ No matching URL found in sitemape_urls: {url}")
    elif result.modified_count > 0:
        updated_sitemap_count += 1  # Increment counter
        logging.info(f"✅ Status updated for {url}")
    else:
        logging.info(f"ℹ️ Status already processed for {url}")


def product_exists(product_url):
    """Check if a product with the given URL already exists in MongoDB."""
    return collection.count_documents({"product_url": product_url}, limit=1) > 0


def load_json_to_mongo(file_path):
    """Load a single JSON file into MongoDB after cleaning empty fields and update the status in sitemape_urls."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        cleaned_data = clean_json(data)  # Remove empty fields
        if not cleaned_data:
            logging.warning(f"⚠️ Moving {file_path} to invalid_format: All fields were empty.")
            shutil.move(file_path, os.path.join(invalid_folder, os.path.basename(file_path)))
            return False

        # Prepare bulk insert
        operations = []
        timestamp = datetime.now(timezone.utc)

        if isinstance(cleaned_data, list):
            for item in cleaned_data:
                if "product_url" in item and product_exists(item["product_url"]):
                    logging.info(f"🚫 Duplicate product skipped: {item['product_url']}")
                    continue  # Skip inserting duplicate

                item["timestamp"] = timestamp
                operations.append(InsertOne(item))

                # Update sitemap status
                if "product_url" in item:
                    update_status_in_sitemap(item["product_url"])
                else:
                    logging.warning(f"⚠️ No product_url found in {file_path}, skipping status update.")

        else:
            if "product_url" in cleaned_data and product_exists(cleaned_data["product_url"]):
                logging.info(f"🚫 Duplicate product skipped: {cleaned_data['product_url']}")
                return False  # Skip inserting duplicate

            cleaned_data["timestamp"] = timestamp
            operations.append(InsertOne(cleaned_data))

            # Update sitemap status
            if "product_url" in cleaned_data:
                update_status_in_sitemap(cleaned_data["product_url"])
            else:
                logging.warning(f"⚠️ No product_url found in {file_path}, skipping status update.")

        if operations:
            for i in range(0, len(operations), BATCH_SIZE):
                try:
                    collection.bulk_write(operations[i : i + BATCH_SIZE], ordered=False)
                except errors.BulkWriteError as e:
                    for err in e.details.get("writeErrors", []):
                        logging.error(f"❌ MongoDB Error: {err['errmsg']}")

        # Move file to backup folder only if processing is successful
        shutil.move(file_path, os.path.join(backup_folder, os.path.basename(file_path)))
        logging.info(f"✅ Successfully processed {file_path} (cleaned empty fields).")
        return True
    except json.JSONDecodeError:
        logging.error(f"❌ JSON decoding error in {file_path}, moving to invalid_format.")
        shutil.move(file_path, os.path.join(invalid_folder, os.path.basename(file_path)))
    except Exception as e:
        logging.error(f"❌ Failed to process {file_path}: {e}, moving to invalid_format.")
        shutil.move(file_path, os.path.join(invalid_folder, os.path.basename(file_path)))
    return False


def process_files():
    """Process all JSON files in the folder in parallel."""
    global updated_sitemap_count  # Use global counter

    if not os.path.exists(folder_path):
        logging.error(f"❌ Folder not found: {folder_path}")
        return
    
    files = [os.path.join(folder_path, f) for f in os.listdir(folder_path) if f.endswith(".json")]
    
    if not files:
        logging.info("📂 No JSON files found in the folder.")
        return
    
    start_time = datetime.now()
    processed_count = 0
    
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as executor:
        results = list(executor.map(load_json_to_mongo, files))
    
    processed_count = sum(results)
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    # Log total sitemap status updates
    logging.info(f"🔄 Total URLs updated to 'processed' in sitemap: {updated_sitemap_count}")
    logging.info(f"🎉 Processing complete: {processed_count}/{len(files)} files successfully processed in {duration:.2f} seconds.")


# Run the process
if __name__ == "__main__":
    process_files()
