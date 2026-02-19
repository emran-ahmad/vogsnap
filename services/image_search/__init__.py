"""
services/image_search
~~~~~~~~~~~~~~~~~~~~~
Standalone CLIP + FAISS feature extraction and similarity search service.

This service can run as:
  1. An importable library (used by apps/api/services/search_service.py)
  2. A standalone CLI tool for building the FAISS index offline

Usage (CLI index builder):
    python -m services.image_search.build_index
"""
