"""Customer repository – userDB.customer collection operations."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from bson import ObjectId
from bson.errors import InvalidId

from packages.database.connection import get_user_db
from packages.database.repositories import BaseRepository


class CustomerRepository(BaseRepository):
    def __init__(self) -> None:
        super().__init__(collection=get_user_db()["customer"])

    async def get_by_uid(self, uid: str) -> Optional[Dict[str, Any]]:
        return await self.find_one({"uid": uid})

    async def get_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        return await self.find_one({"email": email})

    # ── Likes ─────────────────────────────────────────────────────────────────

    async def add_like(self, uid: str, product_oid: ObjectId) -> int:
        return await self.update_one(
            {"uid": uid},
            {"$addToSet": {"liked_products": product_oid}},
            upsert=True,
        )

    async def remove_like(self, uid: str, product_oid: ObjectId) -> int:
        return await self.update_one(
            {"uid": uid},
            {"$pull": {"liked_products": product_oid}},
        )

    async def get_liked_ids(self, uid: str) -> List[ObjectId]:
        doc = await self.find_one({"uid": uid})
        if not doc:
            return []
        return doc.get("liked_products", [])

    # ── Cart ──────────────────────────────────────────────────────────────────

    async def add_to_cart(self, uid: str, product_oid: ObjectId) -> int:
        return await self.update_one(
            {"uid": uid},
            {"$addToSet": {"cart_products": product_oid}},
            upsert=True,
        )

    async def remove_from_cart(self, uid: str, product_oid: ObjectId) -> int:
        return await self.update_one(
            {"uid": uid},
            {"$pull": {"cart_products": product_oid}},
        )

    async def get_cart_ids(self, uid: str) -> List[ObjectId]:
        doc = await self.find_one({"uid": uid})
        if not doc:
            return []
        return doc.get("cart_products", [])

    async def clear_cart(self, uid: str) -> int:
        return await self.update_one(
            {"uid": uid},
            {"$set": {"cart_products": []}},
        )

    # ── Address ───────────────────────────────────────────────────────────────

    async def save_address(self, uid: str, address: Dict[str, Any]) -> Optional[Dict]:
        return await self.find_one_and_update(
            {"uid": uid},
            {"$set": {"shipping_address": address}},
        )

    # ── Follow / Unfollow brands ──────────────────────────────────────────────

    async def follow_brand(self, customer_oid: ObjectId, brand_id: str) -> int:
        return await self.update_one(
            {"_id": customer_oid},
            {"$addToSet": {"following_brands": brand_id}},
        )

    async def unfollow_brand(self, customer_oid: ObjectId, brand_id: str) -> int:
        return await self.update_one(
            {"_id": customer_oid},
            {"$pull": {"following_brands": brand_id}},
        )
