"""Product filter routes – categories & gender.

These are kept as a separate router for backwards compatibility,
but delegate to ProductService.
"""

from fastapi import APIRouter, HTTPException, Query

from apps.api.services.product_service import ProductService

router = APIRouter(tags=["Filter"])


@router.get(
    "/api/products/filter/categories",
    summary="Get all product categories",
)
async def get_categories():
    service = ProductService()
    return await service.list_categories()


@router.get(
    "/api/products/filter/{category}",
    summary="Filter products by category",
)
async def filter_by_category(
    category: str,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
):
    service = ProductService()
    result = await service.get_by_category(category, page=page, limit=limit)
    if not result["data"]:
        raise HTTPException(
            status_code=404, detail=f"No products found for category: {category}"
        )
    return result["data"]


@router.get(
    "/api/products/gender/{gender}",
    summary="Filter products by gender",
)
async def filter_by_gender(
    gender: str,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
):
    service = ProductService()
    result = await service.get_by_gender(gender, page=page, limit=limit)
    if not result["data"]:
        raise HTTPException(
            status_code=404, detail=f"No products found for gender: {gender}"
        )
    return result["data"]
