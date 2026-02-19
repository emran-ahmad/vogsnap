import os
import json
import torch
import numpy as np
from PIL import Image
from pymongo import MongoClient
from tqdm import tqdm
from transformers import CLIPProcessor, CLIPModel
import faiss

device = "cuda" if torch.cuda.is_available() else "cpu"
model_name = "openai/clip-vit-base-patch32"

model = CLIPModel.from_pretrained(model_name).to(device)
processor = CLIPProcessor.from_pretrained(model_name)

# MongoDB setup
client = MongoClient("mongodb://localhost:27017")
db = client["vogsnap_feedDB"]
collection = db["products"]

embedding_path = "product_embeddings.npy"
ids_path = "product_ids.json"

print(f"➡️ Generating embeddings for {collection.count_documents({})} products…")

all_embeddings = []
all_ids = []

for product in tqdm(collection.find()):
    product_id = str(product.get("_id"))

    # Check for image
    if "local_images" not in product or not product["local_images"]:
        print(f"⚠️ Skipping {product_id}: no local_images list found")
        continue

    image_path = product["local_images"][0]
    try:
        image = Image.open(image_path).convert("RGB")
    except Exception as e:
        print(f"⚠️ Skipping {product_id}: error loading image — {e}")
        continue

    # Build text input (truncate to 77 tokens)
    text = f"{product.get('title', '')}. {product.get('description', '')}"
    try:
        text_inputs = processor(text=[text], return_tensors="pt", padding=True, truncation=True, max_length=77)
        image_inputs = processor(images=image, return_tensors="pt")

        image_inputs = {k: v.to(device) for k, v in image_inputs.items()}
        text_inputs = {k: v.to(device) for k, v in text_inputs.items()}

        with torch.no_grad():
            image_features = model.get_image_features(**image_inputs)
            text_features = model.get_text_features(**text_inputs)
            features = (image_features + text_features) / 2
            features = features / features.norm(dim=-1, keepdim=True)

        all_embeddings.append(features.cpu().numpy())
        all_ids.append(product_id)
        print(f"✅ Embedded {product.get('id', '?')}")
    except Exception as e:
        print(f"❌ Error embedding {product_id}: {e}")
        continue

if not all_embeddings:
    print("❌ No embeddings generated. Exiting.")
    exit()

embeddings_np = np.vstack(all_embeddings)
np.save(embedding_path, embeddings_np)

with open(ids_path, "w") as f:
    json.dump(all_ids, f)

# Save FAISS index
index = faiss.IndexFlatIP(embeddings_np.shape[1])
index.add(embeddings_np)
faiss.write_index(index, "clip_faiss.index")

print(f"✅ Saved {len(all_embeddings)} embeddings and FAISS index.")
