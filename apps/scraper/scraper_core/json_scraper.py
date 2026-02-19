"""
JSON scraper – Stage 3 of the ingestion pipeline.

Reads cleaned HTML text files and sends them to Groq LLM to extract
structured product JSON.  Retries on rate limits and handles graceful failures.

Config: GROQ_API_KEY (from packages.config)
"""

from __future__ import annotations

import json
import logging
import os
import random
import re
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from groq import Groq

from packages.config import get_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)s  %(message)s")
logger = logging.getLogger(__name__)

# ── Config ────────────────────────────────────────────────────────────────────
settings = get_settings()
_groq_client = Groq(api_key=settings.GROQ_API_KEY)

INPUT_FOLDER = Path("./clean_data")
OUTPUT_FOLDER = Path("./products_json")
RAW_OUTPUT_FOLDER = Path("./debug_raw")
PROCESSED_LOG_FILE = Path("processed_files.log")

for folder in [OUTPUT_FOLDER, RAW_OUTPUT_FOLDER]:
    folder.mkdir(parents=True, exist_ok=True)

SYSTEM_PROMPT = """
Extract product information with strict accuracy. Return ONLY valid JSON.

Required structure:
{
  "title": "string (max 60 chars)",
  "product_url": "string",
  "description": "string (max 120 chars)",
  "brand_name": "string",
  "product_category": "string (e.g. shoes, top, dress, jeans)",
  "gender": "men | women | unisex",
  "pricing": {
    "regular_price": 1999.00,
    "sale_price": 1499.00,
    "discount_percentage": 25.0,
    "currency": "PKR"
  },
  "availability": {
    "status": "In Stock | Out of Stock | Check Availability",
    "sizes": [{"size": "S", "stock_status": "Available"}]
  },
  "images": ["https://..."],
  "timestamp": "ISO 8601 string"
}

Rules:
- Extract numeric prices only (strip currency symbols, commas).
- 'In Stock' if ANY size shows stock. 'Out of Stock' only if explicitly stated.
- Use 'Traditional Wear' for ethnic clothing.
- Exclude thumbnail/crop/svg image URLs.
- If a field is unknown, use null.
"""


def _load_processed() -> set[str]:
    if PROCESSED_LOG_FILE.exists():
        return set(PROCESSED_LOG_FILE.read_text().splitlines())
    return set()


def _mark_processed(filename: str) -> None:
    with open(PROCESSED_LOG_FILE, "a") as f:
        f.write(filename + "\n")


def _extract_json_block(text: str) -> str:
    match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
    return match.group(1) if match else text.strip()


def process_file(file_path: Path) -> None:
    processed = _load_processed()
    if file_path.name in processed:
        logger.info("Skipping %s (already processed)", file_path.name)
        return

    content = file_path.read_text(encoding="utf-8", errors="ignore")

    for attempt in range(3):
        try:
            response = _groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": content},
                ],
                max_tokens=4096,
                temperature=0.1,
            )
            raw_output = response.choices[0].message.content
            json_str = _extract_json_block(raw_output)
            product = json.loads(json_str)

            output_path = OUTPUT_FOLDER / file_path.with_suffix(".json").name
            output_path.write_text(json.dumps(product, ensure_ascii=False, indent=2))
            _mark_processed(file_path.name)
            logger.info("Extracted → %s", output_path)
            return

        except json.JSONDecodeError as exc:
            logger.warning("JSON decode error for %s (attempt %d): %s", file_path.name, attempt + 1, exc)
        except Exception as exc:
            if "rate_limit" in str(exc).lower():
                wait = 2 ** attempt + random.uniform(0, 1)
                logger.warning("Rate limited. Retrying in %.1fs …", wait)
                time.sleep(wait)
            else:
                logger.error("Groq error for %s: %s", file_path.name, exc)
                return

    logger.error("Giving up on %s after 3 attempts.", file_path.name)


def run(workers: int = 4) -> None:
    files = sorted(INPUT_FOLDER.rglob("*.txt"))
    logger.info("Processing %d scraped files …", len(files))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        pool.map(process_file, files)
    logger.info("JSON extraction complete.")


if __name__ == "__main__":
    run()
