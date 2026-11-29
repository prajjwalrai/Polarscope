"""
Base repository providing common CRUD patterns for MongoDB collections.
"""
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from database.connection import get_collection


def to_object_id(id_str):
    """Safely convert a string to ObjectId. Returns None if invalid."""
    if isinstance(id_str, ObjectId):
        return id_str
    try:
        return ObjectId(str(id_str))
    except (InvalidId, TypeError):
        return None


def now_utc():
    """Return current UTC datetime."""
    return datetime.now(timezone.utc)


class BaseRepository:
    """
    Generic repository wrapping a MongoDB collection.
    Subclasses set `collection_name`.
    """
    collection_name = None

    @classmethod
    def _col(cls):
        return get_collection(cls.collection_name)

    @classmethod
    def _format_doc(cls, doc):
        if doc and isinstance(doc, dict):
            if '_id' in doc and 'id' not in doc:
                doc['id'] = str(doc['_id'])
        return doc

    @classmethod
    def find_by_id(cls, doc_id):
        oid = to_object_id(doc_id)
        if oid is None:
            return None
        return cls._format_doc(cls._col().find_one({'_id': oid}))

    @classmethod
    def find_one(cls, query):
        return cls._format_doc(cls._col().find_one(query))

    @classmethod
    def find_many(cls, query=None, sort=None, skip=0, limit=20, projection=None):
        query = query or {}
        cursor = cls._col().find(query, projection)
        if sort:
            cursor = cursor.sort(sort)
        cursor = cursor.skip(skip).limit(limit)
        return [cls._format_doc(d) for d in cursor]

    @classmethod
    def count(cls, query=None):
        query = query or {}
        return cls._col().count_documents(query)

    @classmethod
    def insert(cls, doc):
        doc.setdefault('created_at', now_utc())
        doc.setdefault('updated_at', now_utc())
        result = cls._col().insert_one(doc)
        return result.inserted_id

    @classmethod
    def update_by_id(cls, doc_id, update_fields):
        oid = to_object_id(doc_id)
        if oid is None:
            return False
        update_fields['updated_at'] = now_utc()
        result = cls._col().update_one(
            {'_id': oid},
            {'$set': update_fields}
        )
        return result.modified_count > 0

    @classmethod
    def delete_by_id(cls, doc_id):
        oid = to_object_id(doc_id)
        if oid is None:
            return False
        result = cls._col().delete_one({'_id': oid})
        return result.deleted_count > 0

    @classmethod
    def text_search(cls, query_text, additional_filters=None, sort=None, skip=0, limit=20):
        """Full-text search using MongoDB text index."""
        search_filter = {'$text': {'$search': query_text}}
        if additional_filters:
            search_filter.update(additional_filters)
        cursor = cls._col().find(
            search_filter,
            {'score': {'$meta': 'textScore'}}
        )
        if sort:
            cursor = cursor.sort(sort)
        else:
            cursor = cursor.sort([('score', {'$meta': 'textScore'})])
        cursor = cursor.skip(skip).limit(limit)
        return [cls._format_doc(d) for d in cursor]

    @classmethod
    def text_search_count(cls, query_text, additional_filters=None):
        search_filter = {'$text': {'$search': query_text}}
        if additional_filters:
            search_filter.update(additional_filters)
        return cls._col().count_documents(search_filter)
