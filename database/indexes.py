"""
MongoDB index definitions.

Run ensure_indexes() once at application startup to create
all necessary indexes. Indexes are idempotent — safe to call repeatedly.
"""
import logging
from pymongo import ASCENDING, DESCENDING, TEXT
from database.connection import get_db

logger = logging.getLogger('polar')


def ensure_indexes():
    """Create all application indexes."""
    db = get_db()

    # --- users ---
    users = db['users']
    users.create_index('email', unique=True)
    users.create_index('username', unique=True)
    users.create_index('role')

    # --- sessions ---
    sessions = db['sessions']
    sessions.create_index('session_key', unique=True)
    sessions.create_index('expires_at')
    sessions.create_index('user_id')

    # --- resources (knowledge repository) ---
    resources = db['resources']
    resources.create_index([('title', TEXT), ('abstract', TEXT)])
    resources.create_index('status')
    resources.create_index('category_id')
    resources.create_index('resource_type')
    resources.create_index([('published_at', DESCENDING)])
    resources.create_index([('created_at', DESCENDING)])

    # --- articles ---
    articles = db['articles']
    articles.create_index([('title', TEXT), ('summary', TEXT)])
    articles.create_index('status')
    articles.create_index([('published_at', DESCENDING)])
    articles.create_index('category_id')

    # --- categories ---
    categories = db['categories']
    categories.create_index('slug', unique=True)
    categories.create_index('name')

    # --- media_assets ---
    media_assets = db['media_assets']
    media_assets.create_index([('title', TEXT), ('caption', TEXT)])
    media_assets.create_index('media_type')
    media_assets.create_index('category_id')
    media_assets.create_index([('created_at', DESCENDING)])

    # --- news ---
    news = db['news']
    news.create_index([('title', TEXT)])
    news.create_index('status')
    news.create_index('news_type')
    news.create_index([('published_at', DESCENDING)])

    # --- bookmarks ---
    bookmarks = db['bookmarks']
    bookmarks.create_index([('user_id', ASCENDING), ('target_id', ASCENDING)], unique=True)
    bookmarks.create_index('user_id')

    # --- feedback ---
    feedback = db['feedback']
    feedback.create_index([('created_at', DESCENDING)])
    feedback.create_index('status')

    # --- audit_log ---
    audit_log = db['audit_log']
    audit_log.create_index([('timestamp', DESCENDING)])
    audit_log.create_index('user_id')
    audit_log.create_index('action')

    logger.info("All MongoDB indexes ensured.")
