"""
Sitemap scraper – Stage 1 of the ingestion pipeline.

Discovers and stores product URLs from brand sitemaps into MongoDB.
Config: MONGO_URI, MONGO_SCRAPER_DB (from packages.config)
"""

from __future__ import annotations

import logging
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from pymongo.errors import DuplicateKeyError
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from packages.config import get_settings

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
)
logger = logging.getLogger(__name__)

# ── Config ────────────────────────────────────────────────────────────────────
settings = get_settings()

from pymongo import MongoClient

_client = MongoClient(settings.MONGO_URI)
_db = _client[settings.MONGO_SCRAPER_DB]
_collection = _db["sitemap_urls"]
_collection.create_index("url", unique=True)

# ── Requests session with retry ───────────────────────────────────────────────
_session = requests.Session()
_retry = Retry(total=5, backoff_factor=0.5, status_forcelist=[500, 502, 503, 504])
_adapter = HTTPAdapter(max_retries=_retry)
_session.mount("http://", _adapter)
_session.mount("https://", _adapter)


def fetch_sitemap_links(sitemap_url: str) -> list[str]:
    """Fetch all <loc> links from a sitemap URL."""
    try:
        response = _session.get(sitemap_url, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "lxml-xml")
        locs = [loc.get_text(strip=True) for loc in soup.find_all("loc")]
        logger.info("Found %d links in %s", len(locs), sitemap_url)
        return locs
    except Exception as exc:
        logger.error("Failed to fetch sitemap %s: %s", sitemap_url, exc)
        return []


def store_url(url: str) -> None:
    """Persist a single product URL to MongoDB, ignoring duplicates."""
    try:
        _collection.insert_one(
            {
                "url": url,
                "domain": urlparse(url).netloc,
                "status": "pending",
                "created_at": datetime.utcnow(),
            }
        )
    except DuplicateKeyError:
        pass  # Already stored – skip silently
    except Exception as exc:
        logger.error("DB error storing %s: %s", url, exc)


def process_sitemap(sitemap_url: str) -> None:
    """Fetch a sitemap and store all product URLs."""
    links = fetch_sitemap_links(sitemap_url)
    for link in links:
        store_url(link)
    logger.info("Stored %d URLs from %s", len(links), sitemap_url)


def run(sitemap_urls: list[str], workers: int = 4) -> None:
    """Process multiple sitemaps concurrently."""
    with ThreadPoolExecutor(max_workers=workers) as pool:
        pool.map(process_sitemap, sitemap_urls)
    logger.info("Sitemap scraping complete.")


if __name__ == "__main__":
    # Example sitemaps (replace with actual brand sitemaps)
    SITEMAPS = [
        "https://www.example-brand.com/sitemap.xml",
    ]
    run(SITEMAPS)
