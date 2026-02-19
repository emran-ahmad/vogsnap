import torch
import clip
from PIL import Image
from torchvision import transforms
from pymongo import MongoClient
from io import BytesIO
import logging
import gc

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
collection = db["product_images"]
logging.info("Connected to MongoDB")

# Define transformations
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize((0.481, 0.457, 0.408), (0.268, 0.261, 0.275))
])

# Process images in batches
batch_size = 32
documents_cursor = collection.find({"image_data": {"$exists": True}}, {"_id": 1, "image_data": 1})
total_processed = 0

logging.info("Processing images in batches...")

batch_docs, batch_images = [], []

for doc in documents_cursor:
    try:
        # Read image directly from binary data without unsqueezing
        image = Image.open(BytesIO(doc["image_data"])).convert("RGB")
        image = transform(image)  # Resulting shape: [3, 224, 224]
        batch_images.append(image)
        batch_docs.append(doc)
    except Exception as e:
        logging.warning(f"Skipping document {doc['_id']}: {e}")
        collection.update_one({"_id": doc["_id"]}, {"$set": {"clip_features": None, "error": str(e)}})
        continue

    # Process batch when full
    if len(batch_images) == batch_size:
        batch_tensors = torch.stack(batch_images).to(device)  # Shape: [batch_size, 3, 224, 224]

        with torch.no_grad():
            batch_features = model.encode_image(batch_tensors)
            batch_features /= batch_features.norm(dim=-1, keepdim=True)

        # Store features in MongoDB
        for idx, doc in enumerate(batch_docs):
            collection.update_one({"_id": doc["_id"]}, {"$set": {"clip_features": batch_features[idx].cpu().tolist()}})

        total_processed += len(batch_images)
        logging.info(f"Processed {total_processed} images...")

        # Clear batch and free memory
        batch_docs, batch_images = [], []
        del batch_tensors, batch_features
        torch.cuda.empty_cache() if device == "cuda" else torch.mps.empty_cache()
        gc.collect()

# Process remaining images (if any)
if batch_images:
    batch_tensors = torch.stack(batch_images).to(device)

    with torch.no_grad():
        batch_features = model.encode_image(batch_tensors)
        batch_features /= batch_features.norm(dim=-1, keepdim=True)

    for idx, doc in enumerate(batch_docs):
        collection.update_one({"_id": doc["_id"]}, {"$set": {"clip_features": batch_features[idx].cpu().tolist()}})

    total_processed += len(batch_images)
    logging.info(f"Processed {total_processed} images...")

logging.info("Feature extraction completed successfully!")
