import numpy as np
import faiss
from pymongo import MongoClient
import json

client = MongoClient("mongodb://localhost:27017")
db = client["vogsnap_feedDB"]
products_col = db["products"]

# Get products with embeddings
products = list(products_col.find({"clip_embedding": {"$exists": True}}))

# Build matrix
vectors = np.array([p["clip_embedding"] for p in products]).astype("float32")
ids = [p["id"] for p in products]

# Save mapping
with open("utils/product_ids.json", "w") as f:
    json.dump(ids, f)

# Build FAISS index
index = faiss.IndexFlatL2(vectors.shape[1])
index.add(vectors)
faiss.write_index(index, "faiss_index.index")
