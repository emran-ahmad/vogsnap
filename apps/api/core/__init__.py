"""apps/api/core — Re-exports for convenience within the api app."""

from packages.config import get_settings, Settings

__all__ = ["get_settings", "Settings"]
