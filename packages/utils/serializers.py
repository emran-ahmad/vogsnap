"""
MongoDB document serializers.

Converts BSON types (ObjectId, datetime) to JSON-safe Python primitives.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from urllib.parse import quote

from bson import ObjectId


def objectid_to_str(value: Any) -> Any:
    """Recursively convert ObjectId → str in any nested structure."""
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, dict):
        return {k: objectid_to_str(v) for k, v in value.items()}
    if isinstance(value, list):
        return [objectid_to_str(item) for item in value]
    return value


def serialize_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    """
    Serialise a single MongoDB document for API responses:
      - ObjectId → str
      - datetime → ISO 8601 string
    """
    if doc is None:
        return {}

    result: Dict[str, Any] = {}
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            result[key] = str(value)
        elif isinstance(value, datetime):
            result[key] = value.isoformat()
        elif isinstance(value, dict):
            result[key] = serialize_doc(value)
        elif isinstance(value, list):
            result[key] = [
                serialize_doc(v) if isinstance(v, dict) else
                str(v) if isinstance(v, ObjectId) else
                v.isoformat() if isinstance(v, datetime) else v
                for v in value
            ]
        else:
            result[key] = value
    return result


def serialize_docs(docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Serialise a list of MongoDB documents."""
    return [serialize_doc(doc) for doc in docs]


def build_image_urls(
    local_paths: List[str],
    *,
    storage_root: str,
    image_host: str,
) -> List[str]:
    """
    Convert absolute local image paths to publicly accessible URLs.

    :param local_paths:   List of absolute paths, e.g. /data/images/foo/1.jpg
    :param storage_root:  Root of the image storage directory, e.g. /data/images
    :param image_host:    Base URL of the image server, e.g. http://localhost:8001
    """
    import os

    urls = []
    for path in local_paths:
        if path.startswith(storage_root):
            rel = os.path.relpath(path, storage_root)
            urls.append(f"{image_host}/{quote(rel)}")
        else:
            urls.append(path)
    return urls
