"""
Scraper pipeline entry point.

Runs all four stages in sequence:
  1. Sitemap scraping
  2. Product HTML scraping
  3. JSON extraction (Groq LLM)
  4. MongoDB load
"""

import asyncio
import logging

logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)s  %(message)s")

    # Stage 1: Sitemap
    logger.info("=== Stage 1: Sitemap Scraping ===")
    from apps.scraper.scraper_core.sitemap_scraper import run as run_sitemap
    run_sitemap([])  # Pass your sitemap URLs here or load from config

    # Stage 2: Product HTML
    logger.info("=== Stage 2: Product Scraping ===")
    from apps.scraper.scraper_core.product_scraper import run as run_products
    asyncio.run(run_products())

    # Stage 3: JSON extraction
    logger.info("=== Stage 3: JSON Extraction ===")
    from apps.scraper.scraper_core.json_scraper import run as run_json
    run_json()

    # Stage 4: MongoDB load
    logger.info("=== Stage 4: Load to MongoDB ===")
    from apps.scraper.scraper_core.load_json import run as run_load
    run_load()

    logger.info("Pipeline complete ✅")


if __name__ == "__main__":
    main()
