"""apps/api/routes — all router registrations."""

from .products import router as products_router
from .search import router as search_router
from .auth import router as auth_router
from .phone_auth import router as phone_auth_router
from .google_auth import router as google_auth_router
from .likes import router as likes_router
from .cart import router as cart_router
from .address import router as address_router
from .follow import router as follow_router
from .brands import router as brands_router
from .designers import router as designers_router
from .users import router as users_router
from .recommendations import router as recommendations_router
from .filter import router as filter_router
from .dashboard import router as dashboard_router

__all__ = [
    "products_router",
    "search_router",
    "auth_router",
    "phone_auth_router",
    "google_auth_router",
    "likes_router",
    "cart_router",
    "address_router",
    "follow_router",
    "brands_router",
    "designers_router",
    "users_router",
    "recommendations_router",
    "filter_router",
    "dashboard_router",
]
