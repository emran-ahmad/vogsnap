import os
import re
import random
import asyncio
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from playwright.async_api import async_playwright
import sys
import logging
from logging.handlers import TimedRotatingFileHandler
from motor.motor_asyncio import AsyncIOMotorClient

# Add project path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Initialize MongoDB connection
async def get_database():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    return client["scraperDB"]

db = asyncio.run(get_database())
collection = db['sitemape_urls']

# CONFIG
OUTPUT_DIR = "./clean_data/"
MAX_CONCURRENT_BROWSERS = 5
LOG_DIR = "./logs"
LOG_FILE = "data_cleaning"

# Ensure log directory exists
os.makedirs(LOG_DIR, exist_ok=True)

# Set up the logger
logger = logging.getLogger("ProductScraper")
logger.setLevel(logging.DEBUG)
log_handler = TimedRotatingFileHandler(os.path.join(LOG_DIR, f"{LOG_FILE}.log"), when="midnight", interval=1, backupCount=7)
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
log_handler.setFormatter(formatter)
logger.addHandler(log_handler)

# Function to extract brand name from URL
def extract_brand_name(url):
    parsed_url = urlparse(url)
    return parsed_url.netloc.split('.')[1]

# Fetch all product links from MongoDB
async def get_all_product_links_from_db():
    all_links = []
    cursor = collection.find({'status': {'$nin': ['processed']}}, {'url': 1})
    async for doc in cursor:
        all_links.append(doc['url'])
    random.shuffle(all_links)
    return all_links

# Check if the URL has already been processed
async def is_processed(url):
    doc = await collection.find_one({'url': url}, {'status': 1})
    if doc and doc.get('status') in [ 'processed']:
        return True
    return False

# Mark the URL as pending in MongoDB before processing
async def mark_as_pending(url):
    await collection.update_one({'url': url}, {'$set': {'status': 'pending'}}, upsert=True)
    logger.info(f"⏳ Marked URL as pending: {url}")

# Log the failed link in MongoDB
async def log_failed_link(url):
    await collection.update_one({'url': url}, {'$set': {'status': 'failed'}}, upsert=True)

# Remove unnecessary HTML elements
def clean_html(soup):
    for tag in soup.find_all(['style', 'script', 'svg', 'link', 'header', 'footer', 'nav', 'aside']):
        tag.decompose()

# Extract cleaned text from HTML
def extract_text(soup):
    return re.sub(r'\s+', ' ', soup.get_text(separator="\n\n", strip=True)).strip()

# Extract image URLs from HTML
def extract_image_urls(soup, base_url):
    image_urls = set()
    for img in soup.find_all("img"):
        src = img.get("src", "").strip()
        if src:
            if src.startswith("//"):
                src = "https:" + src
            elif not src.startswith("http"):
                src = urljoin(base_url, src)
            image_urls.add(src)
    return list(image_urls)

# Process each product
async def process_product(link, browser, index):
    brand_name = extract_brand_name(link)
    if await is_processed(link):
        logger.info(f"✅ Skipping already processed: {link}")
        return

    await mark_as_pending(link)  # Mark as pending before starting processing

    context = await browser.new_context()
    page = await context.new_page()
    try:
        logger.info(f"🌐 Fetching [{index}] {brand_name}: {link}")
        await page.goto(link, wait_until="domcontentloaded")
        html_content = await page.content()
        
        soup = BeautifulSoup(html_content, 'lxml')
        clean_html(soup)
        product_text = extract_text(soup)
        image_urls = extract_image_urls(soup, link)
        
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        safe_filename = re.sub(r'[^\w\-_\.]', '_', urlparse(link).path.strip('/')) + ".txt"
        output_file = os.path.join(OUTPUT_DIR, safe_filename)

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(f"PRODUCT URL:\n{link}\n\n")
            f.write("PRODUCT DETAILS:\n")
            f.write(product_text + "\n\n")
            f.write("IMAGE URLS:\n")
            f.write("\n".join(image_urls))
        
        logger.info(f"✅ Saved cleaned data for {brand_name} - Product {index}")
    except Exception as e:
        logger.error(f"❌ Error processing {link}: {e}")
        await log_failed_link(link)
    finally:
        await page.close()
        await context.close()

# Main scraping function
async def scrape_products_from_db():
    product_links = await get_all_product_links_from_db()
    async with async_playwright() as p:
        browsers = [await p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-images"]) for _ in range(MAX_CONCURRENT_BROWSERS)]
        tasks = []
        for index, link in enumerate(product_links):
            browser = browsers[index % MAX_CONCURRENT_BROWSERS]
            tasks.append(process_product(link, browser, index + 1))
            if len(tasks) >= MAX_CONCURRENT_BROWSERS:
                await asyncio.gather(*tasks)
                tasks = []
                await asyncio.sleep(random.uniform(0.5, 2))
        await asyncio.gather(*tasks)
        for browser in browsers:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape_products_from_db())
