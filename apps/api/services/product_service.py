"""
Product service – business logic for product retrieval & feed assembly.

Responsibilities:
  - Fetch products from the repository
  - Transform local image paths → public URLs using config-driven values
  - Serialise BSON documents for the API response envelope
"""

from __future__ import annotations

from typing import Any, Dict, List

from packages.config import get_settings
from packages.utils.serializers import serialize_doc, build_image_urls
from packages.utils.pagination import paginate, build_skip
from apps.api.repositories import ProductRepository


class ProductService:
    def __init__(self) -> None:
        self._repo = ProductRepository()
        self._settings = get_settings()

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _format(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        """Serialise a product document and resolve image URLs."""
        doc = serialize_doc(doc)
        if "local_images" in doc:
            doc["local_images"] = build_image_urls(
                doc["local_images"],
                storage_root=self._settings.IMAGE_STORAGE_PATH,
                image_host=self._settings.IMAGE_HOST,
            )
        return doc

    # ── Read operations ───────────────────────────────────────────────────────

    async def get_feed(self, *, page: int, limit: int) -> Dict[str, Any]:
        skip = build_skip(page, limit)
        total = await self._repo.count()
        docs = await self._repo.get_paginated(skip=skip, limit=limit)
        return paginate(
            [self._format(d) for d in docs],
            total=total,
            page=page,
            limit=limit,
        )

    async def get_by_id(self, product_id: str) -> Dict[str, Any]:
        doc = await self._repo.find_by_id(product_id)
        if not doc:
            return {}
        return self._format(doc)

    async def get_by_category(
        self, category: str, *, page: int, limit: int
    ) -> Dict[str, Any]:
        skip = build_skip(page, limit)
        total = await self._repo.count(
            {"product_category": {"$regex": f"^{category}$", "$options": "i"}}
        )
        docs = await self._repo.get_by_category(category, skip=skip, limit=limit)
        return paginate(
            [self._format(d) for d in docs],
            total=total,
            page=page,
            limit=limit,
        )

    async def get_by_gender(
        self, gender: str, *, page: int, limit: int
    ) -> Dict[str, Any]:
        skip = build_skip(page, limit)
        total = await self._repo.count(
            {"gender": {"$regex": f"^{gender}$", "$options": "i"}}
        )
        docs = await self._repo.get_by_gender(gender, skip=skip, limit=limit)
        return paginate(
            [self._format(d) for d in docs],
            total=total,
            page=page,
            limit=limit,
        )

    async def list_categories(self) -> List[str]:
        return await self._repo.list_categories()

    async def get_by_ids(self, ids: List[int]) -> List[Dict[str, Any]]:
        docs = await self._repo.get_by_ids(ids)
        return [self._format(d) for d in docs]
