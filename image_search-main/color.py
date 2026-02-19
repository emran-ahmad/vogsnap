import torch
import numpy as np
import cv2
import matplotlib.pyplot as plt
from PIL import Image
from rembg import remove
from transformers import CLIPProcessor, CLIPModel

# === Step 1: Background Removal & Object Extraction ===
def extract_object(image_path):
    """Removes background, extracts the object, and fills the background with white."""
    image = Image.open(image_path).convert("RGBA")
    fg_image = remove(image)  # Remove background

    # Convert to NumPy array
    fg_array = np.array(fg_image)

    # Extract alpha channel and create binary mask
    alpha = fg_array[:, :, 3]
    binary_mask = cv2.threshold(alpha, 1, 255, cv2.THRESH_BINARY)[1]

    # Find contours and extract object region
    contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        x, y, w, h = cv2.boundingRect(max(contours, key=cv2.contourArea))
        object_region = fg_array[y:y+h, x:x+w]

        # Create a white background
        white_bg = np.full((h, w, 4), 255, dtype=np.uint8)  # White background (RGBA)

        # Replace transparent pixels with object pixels
        mask_cropped = binary_mask[y:y+h, x:x+w]
        white_bg[mask_cropped > 0] = object_region[mask_cropped > 0]

        return Image.fromarray(white_bg, "RGBA")  # Return object with white background

    return fg_image  # If no object found, return the image with removed background

# === Step 2: CLIP Feature Extraction & Color Analysis ===
def process_image(image):
    """Processes the cropped image with CLIP and extracts dominant colors."""

    # Load CLIP model
    model_name = "openai/clip-vit-base-patch32"
    processor = CLIPProcessor.from_pretrained(model_name)
    model = CLIPModel.from_pretrained(model_name).to("mps")  # Use M1/M2 GPU

    # Convert to RGB (remove alpha channel)
    image = image.convert("RGB")

    # Process image with CLIP
    inputs = processor(images=image, return_tensors="pt").to("mps")
    with torch.no_grad():
        outputs = model.vision_model(**inputs)

    # Extract object pixels
    image_np = np.array(image).reshape(-1, 3).astype(np.float32)

    # K-Means for dominant color detection
    k = 5  # Extract 5 dominant colors
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
    _, labels, centers = cv2.kmeans(image_np, k, None, criteria, 10, cv2.KMEANS_PP_CENTERS)

    # Compute color percentages
    unique, counts = np.unique(labels, return_counts=True)
    percentages = counts / counts.sum() * 100  # Convert to percentage

    # Define "white or similar" as colors with high brightness
    def is_white(color):
        r, g, b = color
        brightness = (r + g + b) / 3  # Average brightness
        return brightness > 200  # Threshold for white-like colors

    # Filter out white-like colors if their percentage is below 35%
    valid_colors = []
    valid_percentages = []

    for i, color in enumerate(centers):
        if not (is_white(color) and percentages[i] < 60):  # Remove only if <35%
            valid_colors.append(color)
            valid_percentages.append(percentages[i])

    # Sort colors by highest contribution
    sorted_indices = np.argsort(-np.array(valid_percentages))  # Descending order
    top_colors = np.array(valid_colors)[sorted_indices][:3]  # Top 3 colors
    top_percentages = np.array(valid_percentages)[sorted_indices][:3]  # Top 3 percentages

    # Create color blocks for visualization
    color_blocks = [np.ones((100, 100, 3), dtype=np.uint8) * np.uint8(color) for color in top_colors]

    # Display results
    fig, axes = plt.subplots(1, len(top_colors) + 1, figsize=(12, 5))
    axes[0].imshow(image)
    axes[0].set_title("Object with White Background")
    axes[0].axis("off")

    for i in range(len(top_colors)):
        axes[i + 1].imshow(color_blocks[i])
        axes[i + 1].set_title(f"{top_percentages[i]:.1f}%")
        axes[i + 1].axis("off")

    plt.show()

# === RUN PIPELINE ===
input_path = "/Users/imrankhattak/Desktop/imageSearch/images/01e3c7122a5161d5a4a3d2551a34b124_67b8b4e533612b522a62091d.jpg"
white_bg_image = extract_object(input_path)  # Extract object and fill BG with white
process_image(white_bg_image)  # Pass directly for CLIP & color analysis
