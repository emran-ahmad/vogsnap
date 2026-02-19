"""
Recommendation engine.

Algorithm:
  1. Fetch the user's liked product clip_embeddings from MongoDB.
  2. Compute the mean embedding vector (user preference vector).
  3. Search the FAISS index for the top-K most similar products.
  4. Cold-start fallback: if user has no likes, use a default text prompt.

Lazy loading:
  - FAISS index and CLIP model loaded once on first call.
  - Product ID list loaded once on first call.
"""

from __future__ import annotations

import json
import logging
from functools import lru_cache
from typing import List

import numpy as np
import torch
from pymongo import MongoClient

from packages.config import get_settings

logger = logging.getLogger(__name__)


# ── Lazy singletons (loaded on first use) ─────────────────────────────────────

@lru_cache(maxsize=1)
def _load_index():
    import faiss
    settings = get_settings()
    logger.info("Loading recommendation FAISS index: %s", settings.CLIP_FAISS_INDEX_PATH)
    return faiss.read_index(settings.CLIP_FAISS_INDEX_PATH)


@lru_cache(maxsize=1)
def _load_product_ids() -> List[str]:
    settings = get_settings()
    with open(settings.CLIP_PRODUCT_IDS_PATH, "r") as f:
        data = json.load(f)
    # Accept List[str] or List[dict]
    if data and isinstance(data[0], dict):
        return [d["product_id"] for d in data]
    return data


@lru_cache(maxsize=1)
def _load_clip():
    settings = get_settings()
    from transformers import CLIPModel, CLIPProcessor
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = CLIPModel.from_pretrained(settings.CLIP_MODEL_NAME)
    processor = CLIPProcessor.from_pretrained(settings.CLIP_MODEL_NAME)
    return model, processor, device


def _text_to_vector(prompt: str) -> np.ndarray:
    model, processor, device = _load_clip()
    inputs = processor(text=[prompt], return_tensors="pt", padding=True)
    with torch.no_grad():
        features = model.get_text_features(**inputs)
    vec = features.cpu().numpy().astype("float32")
    vec = vec / np.linalg.norm(vec, axis=-1, keepdims=True)
    return vec.reshape(1, -1)


# ── Public API ────────────────────────────────────────────────────────────────

def get_recommendations(user_id: str, *, top_k: int = 50) -> List[str]:
    """
    Return a ranked list of product IDs for the given user.

    :param user_id: The user's MongoDB document ID (string).
    :param top_k:   Maximum number of results.
    :returns:       Ordered list of product ID strings.
    """
    settings = get_settings()
    client = MongoClient(settings.MONGO_URI)
    user_db = client[settings.MONGO_USER_DB]
    feed_db = client[settings.MONGO_FEED_DB]

    customer = user_db["customer"].find_one({"_id": user_id})
    liked_ids = customer.get("liked_products", []) if customer else []

    index = _load_index()
    product_ids = _load_product_ids()

    if liked_ids:
        vectors = []
        for pid in liked_ids:
            product = feed_db["products"].find_one({"id": pid}, {"clip_embedding": 1})
            if product and "clip_embedding" in product:
                vec = np.array(product["clip_embedding"], dtype="float32")
                vectors.append(vec)

        if vectors:
            user_vec = np.mean(vectors, axis=0).reshape(1, -1).astype("float32")
            user_vec = user_vec / np.linalg.norm(user_vec, axis=-1, keepdims=True)
            _, idxs = index.search(user_vec, top_k)
            return [product_ids[i] for i in idxs[0] if 0 <= i < len(product_ids)]

    # Cold-start fallback
    logger.info("Cold-start recommendation for user %s", user_id)
    vector = _text_to_vector("trendy fashion clothing")
    _, idxs = index.search(vector, top_k)
    return [product_ids[i] for i in idxs[0] if 0 <= i < len(product_ids)]
