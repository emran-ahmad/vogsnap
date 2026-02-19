"""Base repository – generic async CRUD over a Motor collection."""

from __future__ import annotations

from typing import Any, Dict, Generic, List, Optional, Type, TypeVar

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorCollection
from pymongo import ReturnDocument

T = TypeVar("T")


class BaseRepository(Generic[T]):
    """
    Generic async repository wrapping a Motor collection.

    Sub-class example::

        class ProductRepository(BaseRepository):
            def __init__(self):
                from packages.database import get_feed_db
                super().__init__(collection=get_feed_db()["products"])
    """

    def __init__(self, collection: AsyncIOMotorCollection) -> None:
        self._col = collection

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _to_oid(id_: str) -> ObjectId:
        try:
            return ObjectId(id_)
        except Exception as exc:
            raise ValueError(f"Invalid ObjectId: {id_!r}") from exc

    # ── Read ──────────────────────────────────────────────────────────────────

    async def find_by_id(self, id_: str) -> Optional[Dict[str, Any]]:
        return await self._col.find_one({"_id": self._to_oid(id_)})

    async def find_one(self, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        return await self._col.find_one(query)

    async def find_many(
        self,
        query: Dict[str, Any] = {},
        *,
        skip: int = 0,
        limit: int = 20,
        sort: Optional[List] = None,
    ) -> List[Dict[str, Any]]:
        cursor = self._col.find(query)
        if sort:
            cursor = cursor.sort(sort)
        cursor = cursor.skip(skip).limit(limit)
        return await cursor.to_list(length=limit)

    async def count(self, query: Dict[str, Any] = {}) -> int:
        return await self._col.count_documents(query)

    async def distinct(self, field: str, query: Dict[str, Any] = {}) -> List:
        return await self._col.distinct(field, query)

    # ── Write ─────────────────────────────────────────────────────────────────

    async def insert_one(self, doc: Dict[str, Any]) -> str:
        result = await self._col.insert_one(doc)
        return str(result.inserted_id)

    async def update_one(
        self,
        query: Dict[str, Any],
        update: Dict[str, Any],
        *,
        upsert: bool = False,
    ) -> int:
        result = await self._col.update_one(query, update, upsert=upsert)
        return result.modified_count

    async def find_one_and_update(
        self,
        query: Dict[str, Any],
        update: Dict[str, Any],
        *,
        return_document: bool = True,
        upsert: bool = False,
    ) -> Optional[Dict[str, Any]]:
        return_doc = (
            ReturnDocument.AFTER if return_document else ReturnDocument.BEFORE
        )
        return await self._col.find_one_and_update(
            query, update, return_document=return_doc, upsert=upsert
        )

    async def delete_one(self, query: Dict[str, Any]) -> int:
        result = await self._col.delete_one(query)
        return result.deleted_count

    async def upsert(
        self, query: Dict[str, Any], doc: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        return await self.find_one_and_update(
            query, {"$set": doc}, upsert=True
        )
