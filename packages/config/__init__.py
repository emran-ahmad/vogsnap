"""
packages/config
~~~~~~~~~~~~~~~
Centralised Pydantic-v2 settings loaded from environment variables / .env file.
All services and apps import from here – no more scattered os.getenv() calls.
"""

from .settings import Settings, get_settings

__all__ = ["Settings", "get_settings"]
