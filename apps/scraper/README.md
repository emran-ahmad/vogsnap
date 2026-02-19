# VogSnap Scraper

4-stage product data pipeline: sitemap discovery → Playwright scraping → Groq LLM extraction → MongoDB ingestion.

## Pipeline Stages

```
Stage 1: sitemap_scraper.py
  Config-driven sitemap fetch (ThreadPoolExecutor)
  → stores product URLs in MongoDB scraperDB.sitemap_urls

Stage 2: product_scraper.py
  Async Playwright browser — loads each URL, captures full page HTML
  → saves cleaned text to local JSON files

Stage 3: json_scraper.py
  Calls Groq (llama-3.3-70b-versatile) on each HTML chunk
  → extracts structured product fields (title, price, brand, images, …)
  → writes validated JSON files

Stage 4: load_json.py
  Bulk-inserts JSON files into MongoDB vogsnap_feedDB.products
  Deduplicates by product URL
  → moves files to processed/ or invalid/ directories
```

## Running

```bash
# Run all 4 stages sequentially
make run-scraper

# With Docker
make scrape
```

## Configuration

All settings are read from `packages/config/settings.py` via environment variables.  
See `.env.example` at the repo root. Key vars:

| Variable | Description |
|---|---|
| `MONGO_URI` | MongoDB connection string |
| `MONGO_SCRAPER_DB` | Database name for sitemap URLs |
| `MONGO_FEED_DB` | Database name for product catalogue |
| `GROQ_API_KEY` | Groq API key for LLM extraction |

## Directory Layout

```
apps/scraper/
├── scraper_core/
│   ├── sitemap_scraper.py   # Stage 1
│   ├── product_scraper.py   # Stage 2
│   ├── json_scraper.py      # Stage 3
│   └── load_json.py         # Stage 4
├── main.py                  # Orchestrator
└── requirements.txt
```

## Notes

- Playwright browsers are installed automatically by `make install-scraper`.
- The scraper respects `robotics.txt` implicitly — add rate limiting / `crawl-delay` as required by each brand.
- Failed Groq extractions are retried with exponential back-off; items that still fail land in `invalid/`.
