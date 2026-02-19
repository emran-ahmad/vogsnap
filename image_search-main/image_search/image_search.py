import torch
import clip
from PIL import Image
from torchvision import transforms
from pymongo import MongoClient
import numpy as np
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Select device
device = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
logging.info(f"Using device: {device}")

# Load CLIP Model
model, preprocess = clip.load("ViT-B/32", device=device)
logging.info("CLIP model loaded successfully")

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["scraperDB"]
image_collection = db["product_images"]
product_collection = db["products"]
logging.info("Connected to MongoDB")

# Define transformation for query image
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize((0.481, 0.457, 0.408), (0.268, 0.261, 0.275))
])

def extract_query_feature(image_path):
    """
    Load a query image, process it using CLIP, and return the normalized feature vector.
    """
    try:
        image = Image.open(image_path).convert("RGB")
        image = transform(image).unsqueeze(0).to(device)  # Add batch dimension
    except Exception as e:
        logging.error(f"Error loading query image: {e}")
        return None

    with torch.no_grad():
        query_feature = model.encode_image(image)
        query_feature /= query_feature.norm(dim=-1, keepdim=True)
    return query_feature.cpu().numpy().flatten()

def search_similar_products(query_feature, top_k=3):
    """
    Compare the query feature vector with stored features and return the top_k similar products.
    """
    # Retrieve documents with clip_features from MongoDB
    docs = list(image_collection.find({"clip_features": {"$ne": None}}, {"_id": 1, "clip_features": 1, "product_id": 1}))
    if not docs:
        logging.info("No documents with clip_features found.")
        return []

    similarities = []
    for doc in docs:
        stored_feature = np.array(doc["clip_features"])
        sim = np.dot(query_feature, stored_feature)  # Compute cosine similarity
        similarities.append((doc, sim))

    # Sort by similarity score in descending order
    similarities.sort(key=lambda x: x[1], reverse=True)
    return similarities[:top_k]

def get_product_details(product_id):
    """
    Fetch full product details from the 'products' collection using product_id.
    """
    product = product_collection.find_one({"_id": product_id})
    return product

if __name__ == "__main__":
    # Provide the query image path
    query_image_path = "/Users/imrankhattak/Downloads/19_M_MenWaistCoatSuit_EMTWCS19-9823_2_75b77f2a-58ac-47d1-b289-8f0221806b90.jpg"  # Update this path

    logging.info("Extracting features for the query image...")
    query_feature = extract_query_feature(query_image_path)
    if query_feature is None:
        logging.error("Failed to extract query image feature.")
        exit(1)

    logging.info("Searching for top 3 similar products...")
    results = search_similar_products(query_feature, top_k=3)

    logging.info("Top 3 similar products:")
    for doc, score in results:
        product_id = doc["product_id"]
        product_details = get_product_details(product_id)

        if product_details:
            logging.info(f"Product Document:\n{product_details}\nSimilarity: {score:.4f}\n")
        else:
            logging.info(f"Product ID: {product_id} not found in 'products' collection.")
