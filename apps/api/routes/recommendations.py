"""
Recommendations routes – /api/recommendations/{user_id}

Uses the CLIP-FAISS based recommendation system.
Falls back to a cold-start prompt if the user has no liked products.
"""

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

from apps.api.services.product_service import ProductService
from services.recommendation.recommend import get_recommendations

router = APIRouter(prefix="/api", tags=["Recommendations"])


@router.get(
    "/recommendations/{user_id}",
    summary="AI-powered personalised product recommendations",
)
async def recommend(
    user_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=1000),
):
    """
    Return personalised product recommendations for a user.

    Uses their liked-product embeddings to find similar items via FAISS.
    Falls back to a cold-start prompt for new users.
    """
    try:
        product_ids = get_recommendations(user_id, top_k=1000)
    except Exception as exc:
        return JSONResponse(
            content={
                "page": page,
                "limit": limit,
                "count": 0,
                "total_available": 0,
                "products": [],
                "error": f"Failed to generate recommendations: {exc}",
            }
        )

    # Deduplicate while preserving ranking order
    seen: set = set()
    unique_ids = []
    for pid in (product_ids or []):
        if pid not in seen:
            seen.add(pid)
            unique_ids.append(pid)

    total = len(unique_ids)
    start = (page - 1) * limit
    paginated = unique_ids[start : start + limit]

    try:
        paginated_int = [int(pid) for pid in paginated]
    except ValueError:
        return JSONResponse(
            content={
                "page": page,
                "limit": limit,
                "count": 0,
                "total_available": total,
                "products": [],
                "error": "Invalid product ID type in recommendations.",
            }
        )

    # Fetch and format products
    service = ProductService()
    products = await service.get_by_ids(paginated_int)

    # Re-sort to match recommendation ranking
    id_to_rank = {pid: idx for idx, pid in enumerate(paginated_int)}
    sorted_products = sorted(
        products, key=lambda p: id_to_rank.get(p.get("id"), 9999)
    )

    return {
        "page": page,
        "limit": limit,
        "count": len(sorted_products),
        "total_available": total,
        "products": sorted_products,
    }
