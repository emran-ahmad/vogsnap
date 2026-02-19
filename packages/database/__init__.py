"""
packages/database
~~~~~~~~~~~~~~~~~
Single MongoDB connection + repository base classes.
"""

from .connection import (
    get_db,
    get_feed_db,
    get_user_db,
    get_scraper_db,
    close_mongo_connection,
    connect_to_mongo,
)

__all__ = [
    "get_db",
    "get_feed_db",
    "get_user_db",
    "get_scraper_db",
    "close_mongo_connection",
    "connect_to_mongo",
]
