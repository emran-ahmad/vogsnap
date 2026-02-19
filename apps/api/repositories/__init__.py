"""apps/api/repositories"""

from .product_repo import ProductRepository
from .customer_repo import CustomerRepository

__all__ = ["ProductRepository", "CustomerRepository"]
