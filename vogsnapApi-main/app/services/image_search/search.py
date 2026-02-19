import torch
import clip
import faiss
import h5py
import pymongo
from PIL import Image
from bson import ObjectId
import os

mongo_uri = os.getenv("MONGO_URI")
# Load CLIP model
device = "mps" if torch.backends.mps.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)

# MongoDB connection
client = pymongo.MongoClient(mongo_uri)  # Adjust if needed
db = client["scraperDB"]  # Replace with actual DB name
products_collection = db["products"]  # Collection storing actual product details

# Load the FAISS index and image features from HDF5
h5_file_path = "/Users/imrankhattak/Desktop/imageSearch/data/image_features.h5"
with h5py.File(h5_file_path, "r") as f:
    image_features_np = f["features"][:]
    product_ids = [ObjectId(pid.decode()) for pid in f["product_ids"][:]]  # Decode ObjectIds

# Initialize FAISS index
index = faiss.IndexFlatIP(image_features_np.shape[1])  # Inner product (cosine similarity)
index.add(image_features_np)  # Add feature vectors to the index

# Function to preprocess the uploaded image
def preprocess_image(uploaded_image_path):
    image = Image.open(uploaded_image_path).convert('RGB')
    return preprocess(image).unsqueeze(0).to(device)

# Function to extract feature vector using CLIP
def extract_image_features(image_tensor):
    with torch.no_grad():
        features = model.encode_image(image_tensor)
    return features / features.norm(dim=-1, keepdim=True)

# Function to search for similar images and retrieve product details
def search_similar_products(query_image_path, top_k=3):
    image_tensor = preprocess_image(query_image_path)
    query_features = extract_image_features(image_tensor)
    
    # Search for similar images in FAISS
    distances, indices = index.search(query_features.cpu().numpy(), top_k)
    
    # Retrieve product details from MongoDB
    matched_products = []
    for idx in indices[0]:
        if idx < 0:
            continue  # Skip invalid indices

        product_id = product_ids[idx]  # Ensure this is an ObjectId
        if not isinstance(product_id, ObjectId):
            product_id = ObjectId(product_id)  # Convert to ObjectId if needed

        # Query MongoDB correctly
        product = products_collection.find_one({"_id": product_id})  
        if product:
            matched_products.append(product)
    
    return matched_products  # Return matched products instead of printing

# Example usage
if __name__ == "__main__":
    uploaded_image_path = "/Users/imrankhattak/Desktop/cropped_sticker.png 01-33-57-572.png"
    results = search_similar_products(uploaded_image_path, top_k=3)
    print(results)  # Print results when running as script
