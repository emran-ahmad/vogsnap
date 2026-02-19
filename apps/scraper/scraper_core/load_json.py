"""
Load JSON – Stage 4 of the ingestion pipeline.

Reads extracted product JSON files and bulk-inserts them into MongoDB.
Marks processed URLs in the sitemap collection.

Config: MONGO_URI, MONGO_FEED_DB, MONGO_SCRAPER_DB (from packages.config)
"""

from __future__ import annotations

import json
import logging
import os
import shutil
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from pymongo import InsertOne, errors, MongoClient

from packages.config import get_settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()

_client = MongoClient(settings.MONGO_URI)
_feed_db = _client[settings.MONGO_FEED_DB]
_scraper_db = _client[settings.MONGO_SCRAPER_DB]
_products_col = _feed_db["products"]
_sitemap_col = _scraper_db["sitemap_urls"]

INPUT_FOLDER = Path("./products_json")
PROCESSED_FOLDER = Path("./processed_json")
INVALID_FOLDER = Path("./invalid_format")
BATCH_SIZE = 500

for folder in [PROCESSED_FOLDER, INVALID_FOLDER]:
    folder.mkdir(exist_ok=True)


def _clean_json(data):
    """Recursively strip null / empty fields from a document."""
    if isinstance(data, dict):
        return {k: _clean_json(v) for k, v in data.items() if v not in ["", None, [], {}]}
    if isinstance(data, list):
        return [_clean_json(v) for v in data if v not in ["", None, [], {}]]
    return data


def _mark_processed(url: str) -> None:
    if url:
        _sitemap_col.update_one({"url": url}, {"$set": {"status": "processed"}})


def _product_exists(product_url: str) -> bool:
    return _products_col.count_documents({"product_url": product_url}, limit=1) > 0


def load_json_file(file_path: Path) -> None:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as exc:
        logger.error("Invalid JSON in %s: %s", file_path, exc)
        shutil.move(str(file_path), INVALID_FOLDER / file_path.name)
        return

    data = _clean_json(data)
    if not data:
        shutil.move(str(file_path), INVALID_FOLDER / file_path.name)
        logger.warning("Empty document in %s – moved to invalid_format", file_path.name)
        return

    product_url = data.get("product_url", "")
    if product_url and _product_exists(product_url):
        logger.info("Duplicate – skipping %s", file_path.name)
        shutil.move(str(file_path), PROCESSED_FOLDER / file_path.name)
        return

    # Enrich with metadata
    data.setdefault("likes", 0)
    data.setdefault("addToCart", 0)
    data.setdefault("shares", 0)
    data["scraped_at"] = datetime.now(timezone.utc)

    try:
        _products_col.insert_one(data)
        _mark_processed(product_url)
        shutil.move(str(file_path), PROCESSED_FOLDER / file_path.name)
        logger.info("Inserted %s", file_path.name)
    except errors.DuplicateKeyError:
        logger.info("Duplicate key – skipping %s", file_path.name)
        shutil.move(str(file_path), PROCESSED_FOLDER / file_path.name)
    except Exception as exc:
        logger.error("Failed to insert %s: %s", file_path.name, exc)


def run(workers: int = 4) -> None:
    files = sorted(INPUT_FOLDER.glob("*.json"))
    logger.info("Loading %d product JSON files into MongoDB …", len(files))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        pool.map(load_json_file, files)
    logger.info("Load complete.")


if __name__ == "__main__":
    run()
