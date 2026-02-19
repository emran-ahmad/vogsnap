import os
import json
import time
import logging
import random
import shutil
import re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from groq import Groq
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)

# Paths
INPUT_FOLDER = Path("./clean_data")
SHUFFLED_FOLDER = Path("./groq_feed/shuffled_data")
OUTPUT_FOLDER = Path("./products_json")
RAW_OUTPUT_FOLDER = Path("./debug_raw")
PROCESSED_LOG_FILE = Path("processed_files.log")  # Log file for processed files

# Ensure necessary folders exist
for folder in [SHUFFLED_FOLDER, OUTPUT_FOLDER, RAW_OUTPUT_FOLDER]:
    folder.mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

SYSTEM_PROMPT = f"""
Extract product information with strict accuracy. Follow ALL rules:

### Critical Extraction Rules:
1. **Stock Status:**
   - 'In Stock' if ANY size is available.
   - Size status priority: Low Stock > Available > Out of Stock.
   - 'Out of Stock' only if explicitly stated.
   - Default: 'Check Availability' if unclear.

2. **Image URLs:**

   - Exclude crop_center, .svg, crop, size, resize, compact, thumbnail, medium etc.

3. **Categorization:**
   - Match to the closest category (e.g., 'Parka' → Winterwear, 'Blazer' → Formalwear).
   - Use 'Traditional Wear' for ethnic clothing.
   - 'Activewear' for performance fabrics.

4. **Pricing:**
   - Extract numeric values only (e.g., Rs. 1,999 → 1999).
   - Calculate discount: ((1 - sale_price/regular_price) * 100).

5. **Sizing:**
   - Capture all mentioned sizes (including numeric: 36, 40, etc.).
   - Assume missing sizes as 'Check Availability'.

### Required Output Structure:
Return a structured JSON object with the following fields:

```json
{{
  "title": "Max 60 characters",
  "product_url": "UR to the product page",
  "description": "Max 60 characters",
  "brand_name": "Brand name",
  "product_category": "shoes, top, buttom, etc.",
  "pricing": {{
    "regular_price": 1999.00,
    "sale_price": 1499.00,
    "discount_percentage": 25.0,
    "currency": "PKR"
  }},
  "availability": {{
    "status": "In Stock",
    "sizes": [
      {{"size": "S", "stock_status": "Low Stock"}},
      {{"size": "M", "stock_status": "Available"}}
    ]
  }},
  "gender": " based on the provided text : men or women or kids",
  "images": {{
   ["image_url_1", "image_url_2", etc ] max 4 images, 
    
  }}
}}
"""

def load_processed_files():
    """Loads processed file names from log file."""
    if not PROCESSED_LOG_FILE.exists():
        return set()
    with open(PROCESSED_LOG_FILE, "r", encoding="utf-8") as f:
        return set(line.strip() for line in f)

def mark_file_processed(file_name):
    """Marks a file as processed by adding it to the log."""
    with open(PROCESSED_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(file_name + "\n")

def call_deepseek(text, retries=3):
    """Calls DeepSeek API and ensures a valid JSON response."""
    for attempt in range(retries):
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "system", "content": SYSTEM_PROMPT},
                          {"role": "user", "content": text}],
                temperature=0.3,
                max_tokens=4096,
                top_p=0.95,
                stop=None,
            )
            raw_output = response.choices[0].message.content.strip()
            return validate_json(raw_output) or raw_output
        except Exception as e:
            logging.error(f"❌ DeepSeek API error: {e}")
            if attempt < retries - 1:
                wait_time = 2 ** attempt
                logging.info(f"🔄 Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                return None

def validate_json(response_text):
    """Ensures the response is valid JSON and removes non-JSON content."""
    try:
        json_match = re.search(r'```json\s*({.*?})\s*```', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
            return json.loads(json_str)
        else:
            logging.error("❌ No valid JSON found in response.")
            return None
    except json.JSONDecodeError:
        logging.error("❌ Invalid JSON response.")
        return None

def shuffle_and_copy_files():
    """Shuffles input files and renames them before processing."""
    all_files = list(INPUT_FOLDER.rglob("*.txt"))
    random.shuffle(all_files)
    
    def copy_file(src_idx):
        src, idx = src_idx
        dst = SHUFFLED_FOLDER / f"shuffled_{idx}.txt"
        shutil.copy2(src, dst)

    with ThreadPoolExecutor(max_workers=os.cpu_count()) as executor:
        executor.map(copy_file, zip(all_files, range(1, len(all_files) + 1)))

    logging.info(f"✅ {len(all_files)} files shuffled and copied.")

def process_files():
    """Reads shuffled files, extracts data, and saves structured JSON."""
    processed_files = load_processed_files()  # Load processed file list

    for file_name in os.listdir(SHUFFLED_FOLDER):
        if not file_name.endswith(".txt"):
            continue
        
        if file_name in processed_files:
            logging.info(f"⏭️ Skipping already processed file: {file_name}")
            continue  # Skip files already processed

        input_path = SHUFFLED_FOLDER / file_name
        output_path = OUTPUT_FOLDER / file_name.replace(".txt", ".json")
        raw_output_path = RAW_OUTPUT_FOLDER / file_name.replace(".txt", "_raw.txt")

        with open(input_path, "r", encoding="utf-8") as f:
            text = f.read()

        logging.info(f"📄 Processing file: {file_name}")
        structured_data = call_deepseek(text)

        if structured_data:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(structured_data, f, indent=4, ensure_ascii=False)
            logging.info(f"✅ Extracted and saved: {output_path}")
            mark_file_processed(file_name)  # Mark file as processed
        else:
            with open(raw_output_path, "w", encoding="utf-8") as f:
                f.write(text)
            logging.warning(f"⚠️ Extraction failed. Raw data saved: {raw_output_path}")

        os.remove(input_path)  # Clean up processed file

    logging.info("🎉 All files processed!")

if __name__ == "__main__":
    shuffle_and_copy_files()
    process_files()
