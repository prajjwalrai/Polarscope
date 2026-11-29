"""
Session repository — MongoDB-backed server-side sessions.
"""
import secrets
from datetime import timedelta
from database.repositories.base import BaseRepository, now_utc, to_object_id


class SessionRepository(BaseRepository):
    collection_name = 'sessions'

    @classmethod
    def create_session(cls, user_id, max_age_seconds=604800):
        """Create a new session and return the session key."""
        session_key = secrets.token_urlsafe(48)
        doc = {
            'session_key': session_key,
            'user_id': to_object_id(user_id),
            'data': {},
            'created_at': now_utc(),
            'expires_at': now_utc() + timedelta(seconds=max_age_seconds),
        }
        cls.insert(doc)
        return session_key

    @classmethod
    def get_session(cls, session_key):
        """Return session doc if valid and not expired."""
        session = cls.find_one({'session_key': session_key})
        if session and session.get('expires_at') and session['expires_at'].replace(tzinfo=None) >= now_utc().replace(tzinfo=None):
            return session
        return None

    @classmethod
    def delete_session(cls, session_key):
        cls._col().delete_one({'session_key': session_key})

    @classmethod
    def delete_user_sessions(cls, user_id):
        cls._col().delete_many({'user_id': to_object_id(user_id)})

    @classmethod
    def rotate_session_key(cls, old_key, max_age_seconds=604800):
        """Replace the session key (after login) to prevent fixation."""
        session = cls.get_session(old_key)
        if not session:
            return None
        new_key = secrets.token_urlsafe(48)
        cls._col().update_one(
            {'session_key': old_key},
            {'$set': {
                'session_key': new_key,
                'expires_at': now_utc() + timedelta(seconds=max_age_seconds),
            }}
        )
        return new_key

    @classmethod
    def cleanup_expired(cls):
        """Remove expired sessions."""
        result = cls._col().delete_many({'expires_at': {'$lt': now_utc()}})
        return result.deleted_count
