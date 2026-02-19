# VogSnap Image Search Service

CLI utility that builds the CLIP + FAISS search index from MongoDB product data, plus the shared recommendation engine.

## What it does

1. **`extract_features.py`** — iterates every product in `vogsnap_feedDB.products`, encodes its title + category using OpenAI CLIP (ViT-B/32), stacks the resulting 512-dim embeddings into a FAISS `IndexFlatIP` (inner product after L2 normalisation = cosine similarity), and saves:
   - `data/clip_faiss.index`
   - `data/product_ids.json`
   - `data/product_embeddings.npy`

2. **`recommendation/recommend.py`** — runtime companion used by the API's `/api/recommendations/{uid}` route.  Lazily loads the FAISS index and CLIP model (once per process) and builds a per-user preference vector from their liked products.

## Running index build

```bash
# From monorepo root
make build-index
# equivalent to:
# PYTHONPATH=. python services/image_search/extract_features.py
```

Re-run whenever significant new products are added to the database.

## Configuration

| Env var | Default | Description |
|---|---|---|
| `CLIP_MODEL_NAME` | `ViT-B/32` | CLIP model variant |
| `CLIP_FAISS_INDEX_PATH` | `data/clip_faiss.index` | Output FAISS index path |
| `CLIP_PRODUCT_IDS_PATH` | `data/product_ids.json` | Ordered product ID list |
| `CLIP_EMBEDDINGS_PATH` | `data/product_embeddings.npy` | Raw embedding matrix |
| `MONGO_URI` | — | MongoDB connection string |
| `MONGO_FEED_DB` | `vogsnap_feedDB` | Database containing products |

All values come from `.env` — see repository root `.env.example`.

## Directory Layout

```
services/
├── image_search/
│   ├── extract_features.py   # Index builder (CLI)
│   └── requirements.txt
└── recommendation/
    └── recommend.py          # Runtime recs (imported by API)
```

## Performance notes

- `IndexFlatIP` is exact; for production catalogues > 1M items consider `IndexIVFFlat` or `IndexHNSWFlat`.
- The CLIP model is ~340 MB; it is loaded only once (lazy `functools.lru_cache`) and shared across requests inside the API process.
