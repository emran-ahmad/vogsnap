"""
Admin dashboard routes – /api/dashboard

HTML admin view for inspecting brand product stats.
Uses rapidfuzz for fuzzy brand name matching.
"""

import os

from fastapi import APIRouter, Query
from fastapi.responses import FileResponse, HTMLResponse
from pymongo import MongoClient
from rapidfuzz import process

from packages.config import get_settings

router = APIRouter(tags=["Dashboard"])


def _get_collection():
    settings = get_settings()
    client = MongoClient(settings.MONGO_URI)
    return client[settings.MONGO_SCRAPER_DB]["products"]


@router.get("/api/dashboard", response_class=HTMLResponse, summary="Brand product dashboard")
async def dashboard(
    brand_name: str = Query(None, description="Enter brand name to search"),
):
    if not brand_name:
        return HTMLResponse(
            """
            <html>
              <head><title>Brand Search</title></head>
              <body>
                <h2>Search for a Brand</h2>
                <form method="get" action="/api/dashboard">
                  <input type="text" name="brand_name" placeholder="Brand name" required>
                  <button type="submit">Search</button>
                </form>
              </body>
            </html>
            """
        )

    collection = _get_collection()
    all_brands = collection.distinct("brand_name")

    best_match, score, _ = process.extractOne(brand_name, all_brands) if all_brands else (None, 0, None)
    matched_brand = best_match if best_match and score > 70 else brand_name

    products = [
        {**p, "_id": str(p["_id"])}
        for p in collection.find(
            {"brand_name": {"$regex": f"^{matched_brand}$", "$options": "i"}}
        )
    ]

    if not products:
        return HTMLResponse(
            f"<h2>No products found for brand: {brand_name}</h2>",
            status_code=404,
        )

    rows = "".join(
        f"<tr><td>{p.get('title','Unknown')}</td>"
        f"<td><a href='/api/dashboard/product/{p['_id']}'>View</a></td></tr>"
        for p in products
    )

    return HTMLResponse(
        f"""
        <html>
          <head><title>{matched_brand} Dashboard</title></head>
          <body>
            <h2>Products for: {matched_brand} ({len(products)} total)</h2>
            <table border="1">
              <tr><th>Title</th><th>Details</th></tr>
              {rows}
            </table>
          </body>
        </html>
        """
    )
