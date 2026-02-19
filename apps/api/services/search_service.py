"""
Visual & text search service – lazy-loaded CLIP + FAISS singleton.

Design decisions:
  - Model + index loaded **once** on first use, not at module import time.
  - All paths and model names driven by packages.config.Settings.
  - Supports image-only, text-only, and combined (multimodal) queries.

Dependencies: torch, clip (openai/clip), faiss-cpu, Pillow
"""

from __future__ import annotations

import io
import json
import logging
from functools import cached_property
from typing import Any, Dict, List, Optional

import numpy as np

from packages.config import get_settings

logger = logging.getLogger(__name__)


class SearchService:
    """
    CLIP + FAISS visual/text search service.

    This class is a lazy singleton – expensive model and index loading
    happens the first time a property is accessed, not at construction.
    """

    def __init__(self) -> None:
        self._settings = get_settings()
        # _model, _preprocess, _index, _metadata loaded lazily below

    # ── Lazy model loading ────────────────────────────────────────────────────

    @cached_property
    def _device(self) -> str:
        import torch
        if torch.backends.mps.is_available():
            return "mps"
        return "cuda" if torch.cuda.is_available() else "cpu"

    @cached_property
    def _clip(self):
        """Load CLIP model + preprocessor (first access only)."""
        import clip  # openai/clip
        logger.info("Loading CLIP model %s on %s …", "ViT-B/32", self._device)
        model, preprocess = clip.load("ViT-B/32", device=self._device)
        logger.info("CLIP model loaded ✅")
        return model, preprocess

    @cached_property
    def _index(self):
        """Load FAISS index from config-driven path (first access only)."""
        import faiss
        path = self._settings.CLIP_FAISS_INDEX_PATH
        logger.info("Loading FAISS index from %s …", path)
        idx = faiss.read_index(path)
        logger.info("FAISS index loaded  (%d vectors) ✅", idx.ntotal)
        return idx

    @cached_property
    def _metadata(self) -> List[Dict[str, Any]]:
        """Load product metadata JSON (product_id list) from config-driven path."""
        path = self._settings.CLIP_PRODUCT_IDS_PATH
        with open(path, "r") as f:
            data = json.load(f)
        # Accept either List[str] (old format) or List[dict] (new format)
        if data and isinstance(data[0], str):
            return [{"product_id": pid} for pid in data]
        return data

    # ── Embedding helpers ─────────────────────────────────────────────────────

    def _embed(
        self,
        image_bytes: Optional[bytes] = None,
        text: Optional[str] = None,
    ) -> np.ndarray:
        import torch
        from PIL import Image
        import clip

        model, preprocess = self._clip
        vecs = []

        if image_bytes:
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            img_tensor = preprocess(image).unsqueeze(0).to(self._device)
            with torch.no_grad():
                img_vec = model.encode_image(img_tensor)
            vecs.append(img_vec)

        if text:
            tokens = clip.tokenize([text], truncate=True).to(self._device)
            with torch.no_grad():
                txt_vec = model.encode_text(tokens)
            vecs.append(txt_vec)

        if not vecs:
            raise ValueError("Provide at least text or image.")

        combined = torch.stack(vecs).mean(dim=0)
        combined = combined / combined.norm(dim=-1, keepdim=True)
        return combined.cpu().detach().numpy().astype("float32")

    # ── Public API ────────────────────────────────────────────────────────────

    def search(
        self,
        *,
        image_bytes: Optional[bytes] = None,
        text: Optional[str] = None,
        top_k: int = 10,
    ) -> List[str]:
        """
        Return a list of product_id strings ranked by visual/text similarity.

        :param image_bytes: Raw bytes of the query image (optional).
        :param text:        Text query string (optional).
        :param top_k:       Number of results to return.
        :raises ValueError: If neither image nor text is provided.
        """
        embedding = self._embed(image_bytes=image_bytes, text=text)
        D, I = self._index.search(embedding, top_k)

        results: List[str] = []
        for idx in I[0]:
            if idx == -1:
                continue
            product_id = self._metadata[idx].get("product_id", "")
            if product_id:
                results.append(product_id)
        return results


# ── Module-level singleton (instantiated lazily) ──────────────────────────────
_search_service: Optional[SearchService] = None


def get_search_service() -> SearchService:
    """Return the module-level SearchService singleton."""
    global _search_service
    if _search_service is None:
        _search_service = SearchService()
    return _search_service
