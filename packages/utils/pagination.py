"""
Reusable pagination helper.

Usage::

    items = await repo.find_many(query, skip=skip, limit=limit)
    return paginate(items, total=total, page=page, limit=limit)
"""

from __future__ import annotations

from typing import Any, Dict, Generic, List, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel):
    """Standardised paginated envelope."""

    page: int
    limit: int
    total: int
    count: int
    has_next: bool
    has_prev: bool
    data: List[Any]


def paginate(
    items: List[Any],
    *,
    total: int,
    page: int,
    limit: int,
) -> Dict[str, Any]:
    """
    Build a paginated response dict.

    :param items:  The items for this page.
    :param total:  Total number of documents matching the filter.
    :param page:   Current page number (1-based).
    :param limit:  Page size.
    """
    return {
        "page": page,
        "limit": limit,
        "total": total,
        "count": len(items),
        "has_next": (page * limit) < total,
        "has_prev": page > 1,
        "data": items,
    }


def build_skip(page: int, limit: int) -> int:
    """Convert page/limit to a MongoDB skip value."""
    return max(0, (page - 1) * limit)
