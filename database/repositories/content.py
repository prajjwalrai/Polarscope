"""
Content repositories for resources, articles, media, news, categories, bookmarks, feedback, and audit log.
"""
from pymongo import DESCENDING
from database.repositories.base import BaseRepository, now_utc, to_object_id


class CategoryRepository(BaseRepository):
    collection_name = 'categories'

    @classmethod
    def find_by_slug(cls, slug):
        return cls.find_one({'slug': slug})

    @classmethod
    def all_sorted(cls):
        return cls.find_many(sort=[('name', 1)], limit=100)


class ResourceRepository(BaseRepository):
    collection_name = 'resources'

    TYPES = ['research_paper', 'report', 'educational', 'publication', 'dataset']

    @classmethod
    def published(cls, skip=0, limit=20, category_id=None, resource_type=None):
        query = {'status': 'published'}
        if category_id:
            query['category_id'] = to_object_id(category_id)
        if resource_type:
            query['resource_type'] = resource_type
        return cls.find_many(query, sort=[('published_at', DESCENDING)], skip=skip, limit=limit)

    @classmethod
    def count_published(cls, category_id=None, resource_type=None):
        query = {'status': 'published'}
        if category_id:
            query['category_id'] = to_object_id(category_id)
        if resource_type:
            query['resource_type'] = resource_type
        return cls.count(query)

    @classmethod
    def search_published(cls, q, skip=0, limit=20, category_id=None, resource_type=None):
        filters = {'status': 'published'}
        if category_id:
            filters['category_id'] = to_object_id(category_id)
        if resource_type:
            filters['resource_type'] = resource_type
        return cls.text_search(q, additional_filters=filters, skip=skip, limit=limit)

    @classmethod
    def search_count_published(cls, q, category_id=None, resource_type=None):
        filters = {'status': 'published'}
        if category_id:
            filters['category_id'] = to_object_id(category_id)
        if resource_type:
            filters['resource_type'] = resource_type
        return cls.text_search_count(q, additional_filters=filters)

    @classmethod
    def recent_published(cls, limit=5):
        return cls.published(limit=limit)


class ArticleRepository(BaseRepository):
    collection_name = 'articles'

    @classmethod
    def published(cls, skip=0, limit=20, category_id=None):
        query = {'status': 'published'}
        if category_id:
            query['category_id'] = to_object_id(category_id)
        return cls.find_many(query, sort=[('published_at', DESCENDING)], skip=skip, limit=limit)

    @classmethod
    def count_published(cls, category_id=None):
        query = {'status': 'published'}
        if category_id:
            query['category_id'] = to_object_id(category_id)
        return cls.count(query)

    @classmethod
    def recent_published(cls, limit=5):
        return cls.published(limit=limit)


class MediaAssetRepository(BaseRepository):
    collection_name = 'media_assets'

    TYPES = ['photograph', 'illustration', 'infographic', 'video']

    @classmethod
    def published(cls, skip=0, limit=24, media_type=None, category_id=None):
        query = {'status': 'published'}
        if media_type:
            query['media_type'] = media_type
        if category_id:
            query['category_id'] = to_object_id(category_id)
        return cls.find_many(query, sort=[('created_at', DESCENDING)], skip=skip, limit=limit)

    @classmethod
    def count_published(cls, media_type=None, category_id=None):
        query = {'status': 'published'}
        if media_type:
            query['media_type'] = media_type
        if category_id:
            query['category_id'] = to_object_id(category_id)
        return cls.count(query)

    @classmethod
    def recent_published(cls, limit=6):
        return cls.published(limit=limit)


class NewsRepository(BaseRepository):
    collection_name = 'news'

    TYPES = ['research_update', 'expedition_dispatch', 'announcement', 'discovery', 'event']

    @classmethod
    def published(cls, skip=0, limit=20, news_type=None):
        query = {'status': 'published'}
        if news_type:
            query['news_type'] = news_type
        return cls.find_many(query, sort=[('published_at', DESCENDING)], skip=skip, limit=limit)

    @classmethod
    def count_published(cls, news_type=None):
        query = {'status': 'published'}
        if news_type:
            query['news_type'] = news_type
        return cls.count(query)

    @classmethod
    def recent_published(cls, limit=5):
        return cls.published(limit=limit)


class BookmarkRepository(BaseRepository):
    collection_name = 'bookmarks'

    @classmethod
    def toggle(cls, user_id, target_id, target_type):
        """Add bookmark if not exists, remove if exists. Returns True if added."""
        uid = to_object_id(user_id)
        tid = to_object_id(target_id)
        existing = cls.find_one({'user_id': uid, 'target_id': tid})
        if existing:
            cls._col().delete_one({'_id': existing['_id']})
            return False
        cls.insert({
            'user_id': uid,
            'target_id': tid,
            'target_type': target_type,
            'created_at': now_utc(),
        })
        return True

    @classmethod
    def user_bookmarks(cls, user_id, target_type=None, skip=0, limit=20):
        query = {'user_id': to_object_id(user_id)}
        if target_type:
            query['target_type'] = target_type
        return cls.find_many(query, sort=[('created_at', DESCENDING)], skip=skip, limit=limit)

    @classmethod
    def is_bookmarked(cls, user_id, target_id):
        return cls.find_one({
            'user_id': to_object_id(user_id),
            'target_id': to_object_id(target_id),
        }) is not None


class FeedbackRepository(BaseRepository):
    collection_name = 'feedback'

    CATEGORIES = [
        ('collaboration', 'Research Collaboration'),
        ('data_access', 'Repository & Data Access'),
        ('outreach', 'Education & Outreach'),
        ('contribution', 'Resource Contribution'),
        ('support', 'Technical Support'),
        ('feedback', 'Feedback & Suggestions'),
    ]

    STATUSES = ['pending', 'resolved']

    @classmethod
    def create_submission(cls, name, email, subject, message, category='collaboration', organization='', user_id=None):
        doc = {
            'name': name.strip(),
            'email': email.strip().lower(),
            'organization': organization.strip() if organization else '',
            'subject': subject.strip(),
            'message': message.strip(),
            'category': category.strip().lower() if category else 'collaboration',
            'user_id': to_object_id(user_id) if user_id else None,
            'status': 'pending',
            'created_at': now_utc(),
        }
        return cls.insert(doc)

    @classmethod
    def search_submissions(cls, query=None, category=None, status=None, skip=0, limit=20):
        filter_dict = {}
        if category:
            filter_dict['category'] = category
        if status:
            filter_dict['status'] = status
        if query:
            regex_q = {'$regex': query.strip(), '$options': 'i'}
            filter_dict['$or'] = [
                {'name': regex_q},
                {'email': regex_q},
                {'organization': regex_q},
                {'subject': regex_q},
                {'message': regex_q},
            ]
        return cls.find_many(filter_dict, sort=[('created_at', DESCENDING)], skip=skip, limit=limit)

    @classmethod
    def count_submissions(cls, query=None, category=None, status=None):
        filter_dict = {}
        if category:
            filter_dict['category'] = category
        if status:
            filter_dict['status'] = status
        if query:
            regex_q = {'$regex': query.strip(), '$options': 'i'}
            filter_dict['$or'] = [
                {'name': regex_q},
                {'email': regex_q},
                {'organization': regex_q},
                {'subject': regex_q},
                {'message': regex_q},
            ]
        return cls.count(filter_dict)


class AuditLogRepository(BaseRepository):
    collection_name = 'audit_log'

    @classmethod
    def log_action(cls, user_id, action, target_type='', target_id=None, details=''):
        cls.insert({
            'user_id': to_object_id(user_id) if user_id else None,
            'action': action,
            'target_type': target_type,
            'target_id': to_object_id(target_id) if target_id else None,
            'details': details,
            'timestamp': now_utc(),
        })

    @classmethod
    def recent(cls, limit=50):
        return cls.find_many(sort=[('timestamp', DESCENDING)], limit=limit)
