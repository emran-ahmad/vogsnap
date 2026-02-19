import os
import requests
import logging
import datetime
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from pymongo.errors import DuplicateKeyError
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from concurrent.futures import ThreadPoolExecutor
from logging.handlers import TimedRotatingFileHandler
import sys

# Ensure log directory exists
log_directory = "logs"
os.makedirs(log_directory, exist_ok=True)

# Set up time-based log rotation (daily rotation)
log_filename = os.path.join(log_directory, "sitemape_urls.log")
log_handler = TimedRotatingFileHandler(log_filename, when="midnight", interval=1, backupCount=7)
log_handler.setLevel(logging.INFO)

# Set up logging with both console and file logging (with rotation)
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    handlers=[
                        logging.StreamHandler(),  # Log to console
                        log_handler  # Log to file with rotation (daily)
                    ])

# MongoDB setup
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.db_connection import get_database  # Import existing MongoDB connection
db = get_database()

collection = db['sitemape_urls']

# Ensure the 'url' field is unique in the collection
collection.create_index("url", unique=True)

# Set up a persistent session with retry logic
session = requests.Session()
retry = Retry(total=5, backoff_factor=0.5, status_forcelist=[500, 502, 503, 504])
adapter = HTTPAdapter(max_retries=retry)
session.mount('http://', adapter)
session.mount('https://', adapter)

def fetch_sitemap_links(sitemap_url):
    """Fetch all <loc> links from a sitemap with retry logic."""
    try:
        response = session.get(sitemap_url, timeout=5)
        response.raise_for_status()  # Will raise an error for non-200 status codes
        soup = BeautifulSoup(response.content, "lxml-xml")
        return [loc.text for loc in soup.find_all("loc")]
    except requests.RequestException as e:
        logging.error(f"❌ Error fetching sitemap {sitemap_url}: {e}")
        return []

def get_product_links(main_sitemap):
    """Extract product links while filtering out CDN links."""
    all_links = fetch_sitemap_links(main_sitemap)
    
    # Identify product sitemaps
    product_sitemaps = [link for link in all_links if "sitemap_products" in link]
    product_links = []

    # Fetch all product sitemap links concurrently
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = executor.map(fetch_sitemap_links, product_sitemaps)

    for sub_links in results:
        product_links.extend(l for l in sub_links if "cdn.shopify.com" not in l)

    return product_links

def extract_brand_name(url):
    """Extract the brand name dynamically from the URL."""
    parsed_url = urlparse(url)
    domain_parts = parsed_url.netloc.split(".")
    
    # Extract main brand name (e.g., "outfitters" from "outfitters.com.pk")
    brand_name = domain_parts[-2] if len(domain_parts) > 2 else domain_parts[0]
    
    return brand_name

def insert_product_urls(product_links, brand_name):
    """Insert product URLs into MongoDB, avoiding duplicates."""
    documents = [{"brand": brand_name, "url": link, "timestamp": datetime.datetime.now()} for link in product_links]
    new_inserted_count = 0
    skipped_count = 0
    
    for document in documents:
        try:
            # Try inserting each document individually to catch duplicates
            collection.insert_one(document)
            new_inserted_count += 1
            logging.info(f"✅ Successfully inserted new product: {document['url']} for {brand_name}")
        except DuplicateKeyError:
            skipped_count += 1
            logging.info(f"⚠️ Skipped duplicate product: {document['url']} for {brand_name}")
        except Exception as e:
            logging.error(f"❌ Error inserting product {document['url']} for {brand_name}: {e}")

    if new_inserted_count > 0:
        logging.info(f"✅ {new_inserted_count} new products inserted for {brand_name}.")
    if skipped_count > 0:
        logging.info(f"⚠️ {skipped_count} duplicate products skipped for {brand_name}.")

def process_single_sitemap(sitemap_url):
    """Process a single sitemap and extract only new product links."""
    logging.info(f"🚀 Processing: {sitemap_url}")
    brand_name = extract_brand_name(sitemap_url)

    # Get new product links from the sitemap
    product_links = get_product_links(sitemap_url)

    if not product_links:
        logging.warning(f"⚠️ No products found in sitemap {sitemap_url}")
    
    # Insert product links into MongoDB
    insert_product_urls(product_links, brand_name)

def process_sitemaps(file_path):
    """Process each sitemap and extract only new products."""
    if not os.path.exists(file_path):
        logging.error(f"❌ Sitemap file not found: {file_path}")
        return

    with open(file_path, "r") as file:
        sitemap_urls = [line.strip() for line in file.readlines() if line.strip()]

    if not sitemap_urls:
        logging.error("❌ No sitemaps found in the file.")
        return

    # Process all sitemaps concurrently
    with ThreadPoolExecutor(max_workers=5) as executor:
        executor.map(process_single_sitemap, sitemap_urls)

# Run the script
process_sitemaps("./sitemaps/sitemaps.txt")
