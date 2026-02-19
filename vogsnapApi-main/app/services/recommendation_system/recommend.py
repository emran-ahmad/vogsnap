import numpy as np
import faiss
from transformers import CLIPModel, CLIPProcessor
import torch
from pymongo import MongoClient

# FAISS index + Mongo setup (unchanged)
index = faiss.read_index("faiss_index.index")

# MongoDB setup
# Connect to MongoDB
mongo_client = MongoClient("mongodb://localhost:27017")

# Access product database
product_db = mongo_client["vogsnap_feedDB"]
products_col = product_db["products"]

# Access user database
user_db = mongo_client["userDB"]
customers_col = user_db["customer"]  

# Load product_ids as needed, e.g.:
product_ids = [p["id"] for p in products_col.find({}, {"id": 1})]

# Load CLIP from transformers
clip_model     = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

def text_to_vector(prompt: str) -> np.ndarray:
    inputs = clip_processor(text=[prompt], return_tensors="pt", padding=True)
    with torch.no_grad():
        text_embeds = clip_model.get_text_features(**inputs)
    return text_embeds.cpu().numpy().astype("float32").reshape(1, -1)

def get_recommendations(user_id: str, top_k: int = 10):
    user = customers_col.find_one({"_id": user_id})
    liked = user.get("liked_products", []) if user else []

    # If user has likes, do the usual average‑vector FAISS search...
    if liked:
        vectors = []
        for pid in liked:
            p = products_col.find_one({"id": pid})
            if p and "clip_embedding" in p:
                vectors.append(p["clip_embedding"])
        if vectors:
            user_vec = np.mean(np.array(vectors), axis=0).reshape(1, -1).astype("float32")
            _, idxs = index.search(user_vec, top_k)
            return [product_ids[i] for i in idxs[0]]

    # Cold‑start fallback: text prompt
    prompt = "men's fashion"
    vector = text_to_vector(prompt)
    _, idxs = index.search(vector, top_k)
    return [product_ids[i] for i in idxs[0]]
