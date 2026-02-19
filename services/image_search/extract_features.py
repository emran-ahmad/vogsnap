"""
Feature extraction utility.

Extracts CLIP embeddings for all products in MongoDB and stores them back
in the document (for recommendation) and saves a FAISS index (for search).

Run:
    python -m services.image_search.extract_features

Environment variables required (see .env.example):
    MONGO_URI, MONGO_FEED_DB, CLIP_FAISS_INDEX_PATH,
    CLIP_PRODUCT_IDS_PATH, CLIP_EMBEDDINGS_PATH, CLIP_MODEL_NAME
"""

from __future__ import annotations

import json
import logging
import sys

import numpy as np
import torch
from PIL import Image
from pymongo import MongoClient
from tqdm import tqdm
from transformers import CLIPModel, CLIPProcessor
import faiss

from packages.config import get_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)s  %(message)s")
logger = logging.getLogger(__name__)


def extract_and_save() -> None:
    settings = get_settings()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model_name = settings.CLIP_MODEL_NAME

    logger.info("Loading CLIP model %s on %s …", model_name, device)
    model = CLIPModel.from_pretrained(model_name).to(device)
    processor = CLIPProcessor.from_pretrained(model_name)

    client = MongoClient(settings.MONGO_URI)
    collection = client[settings.MONGO_FEED_DB]["products"]

    total = collection.count_documents({})
    logger.info("Processing %d products …", total)

    all_embeddings: list = []
    all_ids: list = []

    for product in tqdm(collection.find(), total=total):
        product_id = str(product.get("_id"))

        local_images = product.get("local_images", [])
        if not local_images:
            logger.warning("Skipping %s – no local_images", product_id)
            continue

        try:
            image = Image.open(local_images[0]).convert("RGB")
        except Exception as exc:
            logger.warning("Skipping %s – image load error: %s", product_id, exc)
            continue

        text = f"{product.get('title', '')}. {product.get('description', '')}"
        try:
            img_inputs = processor(images=image, return_tensors="pt")
            txt_inputs = processor(
                text=[text],
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=77,
            )
            img_inputs = {k: v.to(device) for k, v in img_inputs.items()}
            txt_inputs = {k: v.to(device) for k, v in txt_inputs.items()}

            with torch.no_grad():
                img_feat = model.get_image_features(**img_inputs)
                txt_feat = model.get_text_features(**txt_inputs)
                feat = (img_feat + txt_feat) / 2
                feat = feat / feat.norm(dim=-1, keepdim=True)

            vec = feat.cpu().numpy()
            all_embeddings.append(vec)
            all_ids.append(product_id)

            # Store embedding back in the product document for recommendation use
            collection.update_one(
                {"_id": product["_id"]},
                {"$set": {"clip_embedding": vec.flatten().tolist()}},
            )
        except Exception as exc:
            logger.error("Error embedding %s: %s", product_id, exc)
            continue

    if not all_embeddings:
        logger.error("No embeddings generated.")
        sys.exit(1)

    embeddings_np = np.vstack(all_embeddings)

    # Save numpy array
    np.save(settings.CLIP_EMBEDDINGS_PATH, embeddings_np)
    logger.info("Saved embeddings → %s", settings.CLIP_EMBEDDINGS_PATH)

    # Save product ID mapping
    with open(settings.CLIP_PRODUCT_IDS_PATH, "w") as f:
        json.dump([{"product_id": pid} for pid in all_ids], f)
    logger.info("Saved product IDs → %s", settings.CLIP_PRODUCT_IDS_PATH)

    # Build and save FAISS index
    index = faiss.IndexFlatIP(embeddings_np.shape[1])
    index.add(embeddings_np)
    faiss.write_index(index, settings.CLIP_FAISS_INDEX_PATH)
    logger.info(
        "Saved FAISS index (%d vectors) → %s",
        len(all_embeddings),
        settings.CLIP_FAISS_INDEX_PATH,
    )


if __name__ == "__main__":
    extract_and_save()
