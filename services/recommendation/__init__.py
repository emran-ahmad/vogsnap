"""
services/recommendation
~~~~~~~~~~~~~~~~~~~~~~~~
CLIP + FAISS personalised product recommendation service.

This module is imported directly by apps/api/routes/recommendations.py.
"""

from .recommend import get_recommendations

__all__ = ["get_recommendations"]
