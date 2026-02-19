from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
import torch
import clip
import faiss
import json
from PIL import Image
import numpy as np
import io
from pymongo import MongoClient
from bson import ObjectId  # Import ObjectId for MongoDB
from datetime import datetime

router = APIRouter()

# ─── Load Models and Data ──────────────────────────────────────────────
device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)

faiss_index = faiss.read_index("/Users/imrankhattak/Desktop/dataTransform/imageProcessing/product_embeddings.index")
with open("/Users/imrankhattak/Desktop/dataTransform/imageProcessing/product_metadata.json", "r") as f:
    metadata = json.load(f)

DIM = 512
TOP_K = 10

# ─── MongoDB Client Setup ──────────────────────────────────────────────
client = MongoClient("mongodb://localhost:27017/")
db = client["vogsnap_feedDB"]
collection = db["products"]

# ─── Helper: Combined Embedding ─────────────────────────────────────────
def get_combined_embedding(image_bytes=None, text=None):
    vecs = []

    if image_bytes:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        img_tensor = preprocess(image).unsqueeze(0).to(device)
        img_vec = model.encode_image(img_tensor)
        vecs.append(img_vec)

    if text:
        tokens = clip.tokenize([text], truncate=True).to(device)
        txt_vec = model.encode_text(tokens)
        vecs.append(txt_vec)

    if not vecs:
        raise ValueError("Provide at least text or image.")

    combined = torch.stack(vecs).mean(dim=0)
    combined = combined / combined.norm(dim=-1, keepdim=True)
    return combined.cpu().detach().numpy().astype("float32")

# ─── Route: /search ─────────────────────────────────────────────────────
@router.post("/search")
async def search_products(
    text: str = Form(None),
    image: UploadFile = File(None)
):
    # Validate input
    if not text and not image:
        raise HTTPException(status_code=400, detail="At least text or an image must be provided.")
    
    try:
        # Logging the request
        print("INFO - Search request received.")
        print(f"INFO - Text input received: {text}")

        image_bytes = await image.read() if image else None
        embedding = get_combined_embedding(image_bytes, text)
        
        # Perform search in FAISS index
        print("INFO - Embedding computed. Performing search in FAISS index.")
        D, I = faiss_index.search(embedding, TOP_K)
        
        # Check if any products were found
        if I[0][0] == -1:  # FAISS returns -1 for no matches
            return JSONResponse(content={"message": "No matching products found."})
        
        # Extract product_ids from the metadata
        product_ids = [metadata[i]["product_id"] for i in I[0]]
        
        # Convert the product_ids to ObjectId for MongoDB query
        object_ids = [ObjectId(pid) for pid in product_ids]
        
        # Query the database for these product_ids (converted to ObjectId)
        print("INFO - Querying MongoDB database for product details.")
        products = collection.find({"_id": {"$in": object_ids}})
        products_list = list(products)

        # If no products found in the database
        if not products_list:
            return JSONResponse(content={"message": "No products found in the database."})

        # Prepare response data
        response = []
        for product in products_list:
            # Convert datetime to ISO format string
            timestamp = product.get("timestamp")
            if isinstance(timestamp, datetime):
                timestamp = timestamp.isoformat()  # Convert to ISO format string
            
            # Build the product data response
            image_urls = [f"http://172.16.146.141:8001{img}" for img in product.get("local_images", [])]
            product_data = {
                "_id": {"$oid": str(product["_id"])},
                "id": product.get("id", ""),
                "title": product["title"],
                "brand_name": product.get("brand_name", ""),
                "product_url": product.get("product_url", ""),
                "likes": product.get("likes", 0),
                "addToCart": product.get("addToCart", 0),
                "shares": product.get("shares", 0),
                "local_images": image_urls,
                "description": product.get("description", ""),
                "product_category": product.get("product_category", ""),
                "pricing": product.get("pricing", {}),
                "availability": product.get("availability", {}),
                "gender": product.get("gender", ""),
                "timestamp": timestamp  # Use the stringified timestamp
            }
            response.append(product_data)

        # Return the product data as JSON response
        return JSONResponse(content={"results": response})
    
    except Exception as e:
        print(f"ERROR - Error during search process: {str(e)}")
        return JSONResponse(content={"error": str(e)}, status_code=400)
