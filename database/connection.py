"""
MongoDB connection manager.

Provides a singleton-style connection to MongoDB using PyMongo.
Connection parameters are read from Django settings (which reads env vars).
"""
import logging
from pymongo import MongoClient
from django.conf import settings

logger = logging.getLogger('polar')

_client = None
_db = None


def get_client():
    """Return the shared MongoClient instance."""
    global _client
    if _client is None:
        _client = MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=5000)
        logger.info("MongoDB client created for %s", settings.MONGO_URI)
    return _client


def get_db():
    """Return the application database."""
    global _db
    if _db is None:
        _db = get_client()[settings.MONGO_DB_NAME]
        logger.info("Using database: %s", settings.MONGO_DB_NAME)
    return _db


def get_collection(name):
    """Shortcut to get a collection by name."""
    return get_db()[name]


def ping():
    """Test the MongoDB connection. Returns True on success."""
    try:
        get_client().admin.command('ping')
        return True
    except Exception as e:
        logger.error("MongoDB ping failed: %s", e)
        return False
