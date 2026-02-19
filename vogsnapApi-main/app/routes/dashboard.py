from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse, FileResponse
from pymongo import MongoClient
from bson import ObjectId
import os
import matplotlib.pyplot as plt
from rapidfuzz import process

router = APIRouter()

# MongoDB Connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = MongoClient(MONGO_URI)
db = client["scraperDB"]  # Change this to your actual DB name
collection = db["products"]  # Change this to your actual collection name

def generate_chart(product_id, product_name, shares, reviews, likes, orders, cart):
    """Generates a bar chart for product statistics and saves it as an image."""
    labels = ["Shares", "Reviews", "Likes", "Orders", "Added to Cart"]
    values = [shares, reviews, likes, orders, cart]

    plt.figure(figsize=(8, 5))
    plt.bar(labels, values, color=["blue", "green", "red", "purple", "orange"])
    plt.xlabel("Metrics")
    plt.ylabel("Count")
    plt.title(f"Product Stats: {product_name}")

    # Save image with a unique filename
    image_path = f"product_chart_{product_id}.png"
    plt.savefig(image_path)
    plt.close()
    return image_path

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(brand_name: str = Query(None, description="Enter the brand name to search")):
    """Displays an HTML page with products of the given brand, with fuzzy matching support."""
    if not brand_name:
        return HTMLResponse(
            """
            <html>
                <head><title>Brand Search</title></head>
                <body>
                    <h2>Search for a Brand</h2>
                    <form method="get" action="/api/dashboard">
                        <input type="text" name="brand_name" placeholder="Enter brand name" required>
                        <button type="submit">Search</button>
                    </form>
                </body>
            </html>
            """
        )

    # Get all unique brand names from MongoDB
    all_brands = collection.distinct("brand_name")

    # Use rapidfuzz to find the best fuzzy match
    best_match, score, _ = process.extractOne(brand_name, all_brands) if all_brands else (None, 0, None)

    # Apply fuzzy filtering if a close match is found
    matched_brand = best_match if best_match and score > 70 else brand_name

    # Query products
    filters = {"brand_name": {"$regex": f"^{matched_brand}$", "$options": "i"}}
    products_cursor = collection.find(filters)
    products = [{**p, "_id": str(p["_id"])} for p in products_cursor]

    if not products:
        return HTMLResponse(f"<h2>No products found for brand: {brand_name}</h2>", status_code=404)

    total_products = len(products)

    # Generate product list HTML
    product_list_html = "".join(
        f"<tr><td>{p.get('title', 'Unknown')}</td>"
        f"<td><a href='/api/dashboard/product/{p['_id']}'>View Details</a></td></tr>"
        for p in products
    )

    return f"""
    <html>
        <head><title>Brand: {matched_brand}</title></head>
        <body>
            <h2>Brand: {matched_brand} ({total_products} Products)</h2>
            <table border="1">
                <tr><th>Product Name</th><th>Details</th></tr>
                {product_list_html}
            </table>
            <br>
            <a href="/api/dashboard">Search Again</a>
        </body>
    </html>
    """

@router.get("/dashboard/product/{product_id}", response_class=HTMLResponse)
async def product_details(product_id: str):
    """Displays an HTML page with product details and a statistics chart."""
    try:
        product = collection.find_one({"_id": ObjectId(product_id)})
    except:
        return HTMLResponse("<h2>Invalid Product ID</h2>", status_code=400)

    if not product:
        return HTMLResponse("<h2>Product not found</h2>", status_code=404)

    product_name = product.get("title", "Unknown Product")
    engagement = product.get("engagement", {})
    shares = engagement.get("shares", 0)
    reviews = engagement.get("reviews", 0)
    likes = engagement.get("like_counts", 0)
    confirm_order = engagement.get("confirm_order", 0)
    add_to_cart = engagement.get("add_to_cart", 0)

    # Generate the chart
    chart_path = generate_chart(product_id, product_name, shares, reviews, likes, confirm_order, add_to_cart)

    return f"""
    <html>
        <head><title>Product Details</title></head>
        <body>
            <h2>Product: {product_name}</h2>
            <p><b>Shares:</b> {shares}</p>
            <p><b>Reviews:</b> {reviews}</p>
            <p><b>Likes:</b> {likes}</p>
            <p><b>Number of Orders:</b> {confirm_order}</p>
            <p><b>Added to Cart:</b> {add_to_cart}</p>
            <br>
            <img src="/api/dashboard/product/{product_id}/chart" alt="Product Stats">
            <br>
            <a href="/api/dashboard">Back to Brand Products</a>
        </body>
    </html>
    """

@router.get("/dashboard/product/{product_id}/chart")
async def product_chart(product_id: str):
    """Serves the generated product chart as an image."""
    image_path = f"product_chart_{product_id}.png"
    
    # Check if the image exists before serving
    if not os.path.exists(image_path):
        return HTMLResponse("<h2>Chart not found. Please view the product details page first.</h2>", status_code=404)

    return FileResponse(image_path, media_type="image/png")
