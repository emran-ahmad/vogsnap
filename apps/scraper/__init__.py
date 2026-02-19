"""
apps/scraper
~~~~~~~~~~~~
Product ingestion pipeline.

Pipeline stages:
  1. sitemap_scraper  – discovers product URLs from brand sitemaps
  2. product_scraper  – visits each URL via headless Playwright; saves raw HTML
  3. json_scraper     – sends raw HTML to Groq LLM; extracts structured JSON
  4. load_json        – loads structured JSON into MongoDB vogsnap_feedDB.products

Run the full pipeline:
    python -m apps.scraper.main

Or run individual stages:
    python -m apps.scraper.scraper_core.sitemap_scraper
    python -m apps.scraper.scraper_core.product_scraper
    python -m apps.scraper.scraper_core.json_scraper
    python -m apps.scraper.scraper_core.load_json
"""
