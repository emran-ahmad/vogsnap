"""
Shared Product domain models.

These Pydantic schemas are used across apps/api routes and services.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class PricingInfo(BaseModel):
    original: Optional[str] = None
    discounted: Optional[str] = None
    currency: Optional[str] = "PKR"


class AvailabilityInfo(BaseModel):
    in_stock: Optional[bool] = True
    sizes: Optional[List[str]] = []


class Product(BaseModel):
    """Full product document as stored in vogsnap_feedDB.products."""

    id: str
    title: str
    brand_name: Optional[str] = None
    product_url: Optional[str] = None
    description: Optional[str] = None
    product_category: Optional[str] = None
    gender: Optional[str] = None
    likes: int = 0
    addToCart: int = 0
    shares: int = 0
    local_images: List[str] = Field(default_factory=list)
    pricing: Optional[Dict[str, Any]] = None
    availability: Optional[Dict[str, Any]] = None
    timestamp: Optional[str] = None


class ProductSummary(BaseModel):
    """Lightweight product card shown in lists and feeds."""

    id: str
    title: str
    brand_name: Optional[str] = None
    product_category: Optional[str] = None
    gender: Optional[str] = None
    image_url: Optional[str] = None
    likes: int = 0
    pricing: Optional[Dict[str, Any]] = None
