"""packages/models — shared domain models (Pydantic v2)."""

from .product import Product, ProductSummary
from .user import User, UserOut, ShippingAddress

__all__ = ["Product", "ProductSummary", "User", "UserOut", "ShippingAddress"]
