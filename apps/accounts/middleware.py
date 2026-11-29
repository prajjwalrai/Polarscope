"""
MongoDB-backed session middleware.

Replaces Django's default session middleware entirely.
Reads/writes session data from the MongoDB 'sessions' collection.
Attaches `request.current_user` for authenticated users.
"""
from django.conf import settings
from database.repositories.sessions import SessionRepository
from database.repositories.users import UserRepository
from database.repositories.base import to_object_id


class MongoSessionMiddleware:
    """
    On each request:
    1. Read session cookie → look up session in MongoDB.
    2. Attach request.session_data and request.current_user.
    3. On response: set/refresh the session cookie.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.cookie_name = getattr(settings, 'SESSION_COOKIE_NAME', 'polar_session')
        self.cookie_age = getattr(settings, 'SESSION_COOKIE_AGE', 604800)
        self.cookie_httponly = getattr(settings, 'SESSION_COOKIE_HTTPONLY', True)
        self.cookie_samesite = getattr(settings, 'SESSION_COOKIE_SAMESITE', 'Lax')
        self.cookie_secure = getattr(settings, 'SESSION_COOKIE_SECURE', False)

    def __call__(self, request):
        session_key = request.COOKIES.get(self.cookie_name)
        session = None
        user = None

        if session_key:
            session = SessionRepository.get_session(session_key)
            if session and session.get('user_id'):
                user = UserRepository.find_by_id(session['user_id'])
                if user and not user.get('is_active', True):
                    user = None

        request.session_key = session_key if session else None
        request.session_data = session.get('data', {}) if session else {}
        request.current_user = user
        request._new_session_key = None  # set by login to trigger cookie update

        response = self.get_response(request)

        # If login created a new session, set the cookie
        new_key = getattr(request, '_new_session_key', None)
        if new_key:
            response.set_cookie(
                self.cookie_name,
                new_key,
                max_age=self.cookie_age,
                httponly=self.cookie_httponly,
                samesite=self.cookie_samesite,
                secure=self.cookie_secure,
            )
        # If logout cleared the session
        elif getattr(request, '_delete_session', False):
            response.delete_cookie(self.cookie_name)

        return response
