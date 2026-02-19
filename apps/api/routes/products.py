"""
Product routes – /api/products

Only handles request validation and response shaping.
All business logic lives in ProductService.
"""

from fastapi import APIRouter, HTTPException, Query
from fastapi.encoders import jsonable_encoder

from apps.api.services.product_service import ProductService

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.get("", summary="Paginated product feed")
async def get_products(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
):
    """Return a paginated list of products sorted by newest first."""
    service = ProductService()
    return await service.get_feed(page=page, limit=limit)


@router.get("/categories", summary="List all product categories")
async def list_categories():
    """Return all unique, non-empty product category strings."""
    service = ProductService()
    categories = await service.list_categories()
    return {"categories": categories}


@router.get("/filter/categories", summary="Alias – list categories")
async def list_categories_alias():
    service = ProductService()
    categories = await service.list_categories()
    return categories


@router.get("/filter/{category}", summary="Products by category")
async def products_by_category(
    category: str,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
):
    service = ProductService()
    result = await service.get_by_category(category, page=page, limit=limit)
    if not result["data"]:
        raise HTTPException(
            status_code=404, detail=f"No products found for category '{category}'"
        )
    return result


@router.get("/gender/{gender}", summary="Products by gender")
async def products_by_gender(
    gender: str,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
):
    service = ProductService()
    result = await service.get_by_gender(gender, page=page, limit=limit)
    if not result["data"]:
        raise HTTPException(
            status_code=404, detail=f"No products found for gender '{gender}'"
        )
    return result


@router.get("/{product_id}", summary="Single product by ID")
async def get_product_by_id(product_id: str):
    """Fetch a single product by its MongoDB ObjectId."""
    service = ProductService()
    doc = await service.get_by_id(product_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Product not found.")
    return jsonable_encoder(doc)
