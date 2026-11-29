"""
User repository — registration, lookup, authentication helpers.
Password hashing uses bcrypt.
"""
import bcrypt
from database.repositories.base import BaseRepository, now_utc


class UserRepository(BaseRepository):
    collection_name = 'users'

    ROLE_USER = 'user'
    ROLE_ADMIN = 'admin'

    @classmethod
    def hash_password(cls, raw_password):
        return bcrypt.hashpw(raw_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    @classmethod
    def check_password(cls, raw_password, hashed):
        return bcrypt.checkpw(raw_password.encode('utf-8'), hashed.encode('utf-8'))

    @classmethod
    def find_by_email(cls, email):
        return cls.find_one({'email': email.strip().lower()})

    @classmethod
    def find_by_username(cls, username):
        return cls.find_one({'username': username.strip().lower()})

    @classmethod
    def create_user(cls, username, email, password, display_name='', role=None):
        role = role or cls.ROLE_USER
        doc = {
            'username': username.strip().lower(),
            'email': email.strip().lower(),
            'password_hash': cls.hash_password(password),
            'display_name': display_name or username,
            'role': role,
            'is_active': True,
            'created_at': now_utc(),
            'updated_at': now_utc(),
        }
        return cls.insert(doc)

    @classmethod
    def find_by_identifier(cls, identifier):
        """Lookup user by either email or username (case-insensitive)."""
        val = identifier.strip().lower()
        if '@' in val:
            return cls.find_by_email(val)
        user = cls.find_by_username(val)
        if not user:
            user = cls.find_by_email(val)
        return user

    @classmethod
    def authenticate(cls, identifier, password):
        """Return user doc if credentials (email or username) are valid, else None."""
        user = cls.find_by_identifier(identifier)
        if user and user.get('is_active') and cls.check_password(password, user['password_hash']):
            # Update last_login timestamp
            try:
                cls.update_by_id(user['_id'], {'last_login': now_utc()})
                user['last_login'] = now_utc()
            except Exception:
                pass
            return user
        return None

    @classmethod
    def count_by_role(cls, role):
        return cls.count({'role': role})
