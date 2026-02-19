"""Product repository – query helpers for vogsnap_feedDB.products."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from packages.database.connection import get_feed_db
from packages.database.repositories import BaseRepository


class ProductRepository(BaseRepository):
    def __init__(self) -> None:
        super().__init__(collection=get_feed_db()["products"])

    async def get_paginated(
        self, *, skip: int, limit: int
    ) -> List[Dict[str, Any]]:
        return await self.find_many(
            {}, skip=skip, limit=limit, sort=[("timestamp", -1)]
        )

    async def get_by_category(
        self, category: str, *, skip: int, limit: int
    ) -> List[Dict[str, Any]]:
        escaped = re.escape(category)
        query = {"product_category": {"$regex": f"^{escaped}$", "$options": "i"}}
        return await self.find_many(query, skip=skip, limit=limit)

    async def get_by_gender(
        self, gender: str, *, skip: int, limit: int
    ) -> List[Dict[str, Any]]:
        escaped = re.escape(gender)
        query = {"gender": {"$regex": f"^{escaped}$", "$options": "i"}}
        return await self.find_many(query, skip=skip, limit=limit)

    async def get_by_ids(self, ids: List[int]) -> List[Dict[str, Any]]:
        return await self.find_many({"id": {"$in": ids}})

    async def increment_likes(self, product_id: str) -> None:
        from bson import ObjectId
        await self.update_one(
            {"_id": ObjectId(product_id)},
            {"$inc": {"likes": 1}},
        )

    async def decrement_likes(self, product_id: str) -> None:
        from bson import ObjectId
        await self.update_one(
            {"_id": ObjectId(product_id)},
            {"$inc": {"likes": -1}},
        )

    async def increment_cart(self, product_id: str) -> None:
        from bson import ObjectId
        await self.update_one(
            {"_id": ObjectId(product_id)},
            {"$inc": {"addToCart": 1}},
        )

    async def list_categories(self) -> List[str]:
        raw = await self.distinct("product_category")
        return sorted([c for c in raw if c and isinstance(c, str)])
