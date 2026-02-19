"""
Product scraper – Stage 2 of the ingestion pipeline.

Visits pending product URLs via headless Playwright and saves cleaned HTML text
to disk for the JSON extraction stage.

Config: MONGO_URI, MONGO_SCRAPER_DB (from packages.config)
"""

from __future__ import annotations

import asyncio
import logging
import os
import random
import re
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
from motor.motor_asyncio import AsyncIOMotorClient
from playwright.async_api import async_playwright

from packages.config import get_settings

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_DIR = Path("./logs")
LOG_DIR.mkdir(exist_ok=True)
_handler = TimedRotatingFileHandler(
    LOG_DIR / "product_scraper.log", when="midnight", interval=1, backupCount=7
)
_handler.setFormatter(logging.Formatter("%(asctime)s  %(name)s  %(levelname)s  %(message)s"))

logger = logging.getLogger("ProductScraper")
logger.setLevel(logging.INFO)
logger.addHandler(_handler)

# ── Config ────────────────────────────────────────────────────────────────────
settings = get_settings()
OUTPUT_DIR = Path("./clean_data")
OUTPUT_DIR.mkdir(exist_ok=True)
MAX_CONCURRENT_BROWSERS = 5


# ── DB helpers ────────────────────────────────────────────────────────────────
async def _get_collection():
    client = AsyncIOMotorClient(settings.MONGO_URI)
    return client[settings.MONGO_SCRAPER_DB]["sitemap_urls"]


# ── HTML processing ───────────────────────────────────────────────────────────
def _clean_html(soup: BeautifulSoup) -> None:
    for tag in soup.find_all(["style", "script", "svg", "link", "header", "footer", "nav", "aside"]):
        tag.decompose()


def _extract_text(soup: BeautifulSoup) -> str:
    return re.sub(r"\s+", " ", soup.get_text(separator="\n\n", strip=True)).strip()


def _extract_images(soup: BeautifulSoup, base_url: str) -> list[str]:
    urls = set()
    for img in soup.find_all("img"):
        src = img.get("src", "").strip()
        if not src:
            continue
        if src.startswith("//"):
            src = "https:" + src
        elif not src.startswith("http"):
            src = urljoin(base_url, src)
        urls.add(src)
    return list(urls)


def _brand_from_url(url: str) -> str:
    return urlparse(url).netloc.split(".")[1] if "." in urlparse(url).netloc else "unknown"


# ── Core scraping logic ───────────────────────────────────────────────────────
async def process_product(link: str, browser, index: int) -> None:
    collection = await _get_collection()
    doc = await collection.find_one({"url": link}, {"status": 1})
    if doc and doc.get("status") == "processed":
        logger.info("Skipping already processed: %s", link)
        return

    await collection.update_one({"url": link}, {"$set": {"status": "pending"}}, upsert=True)

    brand_name = _brand_from_url(link)
    brand_dir = OUTPUT_DIR / brand_name
    brand_dir.mkdir(exist_ok=True)
    out_file = brand_dir / f"product_{index}.txt"

    page = None
    try:
        page = await browser.new_page(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        )
        await page.goto(link, wait_until="networkidle", timeout=30_000)
        html = await page.content()
        soup = BeautifulSoup(html, "lxml")
        _clean_html(soup)

        text = _extract_text(soup)
        images = _extract_images(soup, link)

        with open(out_file, "w", encoding="utf-8") as f:
            f.write(f"URL: {link}\n\nIMAGES:\n{chr(10).join(images)}\n\nCONTENT:\n{text}")

        await collection.update_one({"url": link}, {"$set": {"status": "processed"}})
        logger.info("Scraped %s → %s", link, out_file)

    except Exception as exc:
        logger.error("Failed to scrape %s: %s", link, exc)
        if collection:
            await collection.update_one({"url": link}, {"$set": {"status": "failed"}})
    finally:
        if page:
            await page.close()


async def run() -> None:
    collection = await _get_collection()
    links = []
    async for doc in collection.find({"status": {"$nin": ["processed"]}}, {"url": 1}):
        links.append(doc["url"])
    random.shuffle(links)

    logger.info("Starting scrape of %d URLs …", len(links))
    sem = asyncio.Semaphore(MAX_CONCURRENT_BROWSERS)

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)

        async def _bounded(link: str, idx: int) -> None:
            async with sem:
                await process_product(link, browser, idx)

        await asyncio.gather(*[_bounded(link, i) for i, link in enumerate(links)])
        await browser.close()

    logger.info("Product scraping complete.")


if __name__ == "__main__":
    asyncio.run(run())
