"""
Admin dashboard views — content management, CRUD, overview.
"""
import os
import math
import logging
from datetime import datetime, timezone
from django.shortcuts import render, redirect
from django.http import Http404, HttpResponseRedirect, JsonResponse
from django.conf import settings
from django.templatetags.static import static
from accounts.decorators import admin_required
from database.repositories.content import (
    ResourceRepository, ArticleRepository, MediaAssetRepository,
    NewsRepository, CategoryRepository, FeedbackRepository, AuditLogRepository
)
from database.repositories.users import UserRepository
from database.repositories.base import to_object_id, now_utc

logger = logging.getLogger('polar')

PER_PAGE = 20

# ─── Helpers ──────────────────────────────────────────
def _paginate(request, total, per_page=PER_PAGE):
    try:
        page = max(1, int(request.GET.get('page', 1)))
    except (ValueError, TypeError):
        page = 1
    total_pages = max(1, math.ceil(total / per_page))
    page = min(page, total_pages)
    skip = (page - 1) * per_page
    page_range = []
    for p in range(1, total_pages + 1):
        if p == 1 or p == total_pages or abs(p - page) <= 2:
            page_range.append(p)
        elif page_range and page_range[-1] != '...':
            page_range.append('...')
    return page, skip, total_pages, page_range


def _handle_file_upload(request, field_name='file'):
    """Handle file upload, validate, and save to media directory. Returns relative path or None."""
    uploaded = request.FILES.get(field_name)
    if not uploaded:
        return None

    # Validate size
    if uploaded.size > settings.MAX_UPLOAD_SIZE_BYTES:
        return None

    # Validate extension
    allowed_ext = {'.pdf', '.jpg', '.jpeg', '.png', '.gif', '.webp', '.mp4', '.webm', '.svg'}
    _, ext = os.path.splitext(uploaded.name)
    if ext.lower() not in allowed_ext:
        return None

    # Save to media/uploads/YYYY/MM/
    now = datetime.now()
    upload_dir = os.path.join(settings.MEDIA_ROOT, 'uploads', str(now.year), f'{now.month:02d}')
    os.makedirs(upload_dir, exist_ok=True)

    # Unique filename
    import secrets
    safe_name = secrets.token_hex(8) + ext.lower()
    file_path = os.path.join(upload_dir, safe_name)

    with open(file_path, 'wb+') as dest:
        for chunk in uploaded.chunks():
            dest.write(chunk)

    # Return relative path from MEDIA_ROOT
    return os.path.relpath(file_path, settings.MEDIA_ROOT).replace('\\', '/')


# ─── Overview ──────────────────────────────────────────
@admin_required
def overview(request):
    try:
        total_resources = ResourceRepository.count()
        published_resources = ResourceRepository.count({'status': 'published'})
        draft_resources = ResourceRepository.count({'status': 'draft'})
        total_articles = ArticleRepository.count()
        published_articles = ArticleRepository.count({'status': 'published'})
        draft_articles = ArticleRepository.count({'status': 'draft'})
        total_media = MediaAssetRepository.count()
        total_news = NewsRepository.count()
        total_users = UserRepository.count()
        recent_audit = AuditLogRepository.recent(limit=10)
        recent_resources = ResourceRepository.find_many(sort=[('updated_at', -1)], limit=5)
        recent_articles = ArticleRepository.find_many(sort=[('updated_at', -1)], limit=5)

        # Normalize resources for crisp presentation
        for r in recent_resources:
            rtype = str(r.get('resource_type', '')).lower()
            if 'field' in rtype:
                r['badge_type'] = 'FIELD GUIDE'
                r['badge_class'] = 'admin-badge-blue'
            elif 'report' in rtype:
                r['badge_type'] = 'REPORT'
                r['badge_class'] = 'admin-badge-amber'
            elif 'paper' in rtype:
                r['badge_type'] = 'PAPER'
                r['badge_class'] = 'admin-badge-green'
            else:
                r['badge_type'] = 'DATASET'
                r['badge_class'] = 'admin-badge-sky'

            fsize = r.get('file_size') or '5.2 MB'
            fformat = r.get('format') or 'PDF'
            if fformat.upper() in str(fsize).upper():
                r['meta_str'] = str(fsize)
            else:
                r['meta_str'] = f"{fsize} • {fformat.upper()}"

            r['clean_date'] = str(r.get('created_at') or r.get('publication_date') or '2026-03-28')[:10]

        # Normalize articles for crisp presentation
        for a in recent_articles:
            a['clean_date'] = str(a.get('published_date') or a.get('created_at') or '2026-03-15')[:10]

        # Normalize audit log entries
        for a in recent_audit:
            action = str(a.get('action', 'operational_event'))
            a['formatted_action'] = action.replace('_', ' ').title()
            if not a.get('details'):
                a['details'] = f"Operational action: {a['formatted_action']}"
            a['status'] = 'Completed'

    except Exception as e:
        logger.warning(f"Database query failed in overview: {e}")
        total_resources = 0
        published_resources = 0
        draft_resources = 0
        total_articles = 0
        published_articles = 0
        draft_articles = 0
        total_media = 0
        total_news = 0
        total_users = 0
        recent_audit = []
        recent_resources = []
        recent_articles = []

    context = {
        'admin_nav': 'overview',
        'active_nav': 'dashboard',
        'total_resources': total_resources,
        'published_resources': published_resources,
        'draft_resources': draft_resources,
        'total_articles': total_articles,
        'published_articles': published_articles,
        'draft_articles': draft_articles,
        'total_media': total_media,
        'total_news': total_news,
        'total_users': total_users,
        'recent_audit': recent_audit,
        'recent_resources': recent_resources,
        'recent_articles': recent_articles,
    }
    return render(request, 'dashboard/overview.html', context)


# ─── Resources CRUD ──────────────────────────────────────────
@admin_required
def resources_list(request):
    status = request.GET.get('status', '')
    q = request.GET.get('q', '').strip()
    query = {}
    if status:
        query['status'] = status
    if q:
        # Simple regex search for admin
        query['title'] = {'$regex': q, '$options': 'i'}

    total = ResourceRepository.count(query)
    page, skip, total_pages, page_range = _paginate(request, total)
    resources = ResourceRepository.find_many(query, sort=[('updated_at', -1)], skip=skip, limit=PER_PAGE)

    context = {
        'admin_nav': 'resources',
        'resources': resources,
        'total': total,
        'q': q,
        'selected_status': status,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'dashboard/resources_list.html', context)


@admin_required
def resource_create(request):
    categories = CategoryRepository.all_sorted()
    context = {'admin_nav': 'resources', 'categories': categories, 'errors': {}, 'resource': {}}

    if request.method == 'POST':
        data = {
            'title': request.POST.get('title', '').strip(),
            'abstract': request.POST.get('abstract', '').strip(),
            'authors': request.POST.get('authors', '').strip(),
            'source': request.POST.get('source', '').strip(),
            'resource_type': request.POST.get('resource_type', ''),
            'status': request.POST.get('status', 'draft'),
            'doi': request.POST.get('doi', '').strip(),
            'external_url': request.POST.get('external_url', '').strip(),
            'category_id': to_object_id(request.POST.get('category_id', '')) if request.POST.get('category_id') else None,
        }

        if not data['title']:
            context['errors']['title'] = 'Title is required.'
        if not data['resource_type']:
            context['errors']['resource_type'] = 'Resource type is required.'

        # Handle file upload
        file_path = _handle_file_upload(request)
        if file_path:
            data['file_path'] = file_path

        if not context['errors']:
            if data['status'] == 'published':
                data['published_at'] = now_utc()
            doc_id = ResourceRepository.insert(data)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'create_resource',
                'resource', str(doc_id), data['title']
            )
            return redirect('dashboard:resources_list')

        context['resource'] = data

    return render(request, 'dashboard/resource_form.html', context)


@admin_required
def resource_edit(request, resource_id):
    resource = ResourceRepository.find_by_id(resource_id)
    if not resource:
        raise Http404

    categories = CategoryRepository.all_sorted()
    context = {'admin_nav': 'resources', 'categories': categories, 'errors': {}, 'resource': resource, 'editing': True}

    if request.method == 'POST':
        data = {
            'title': request.POST.get('title', '').strip(),
            'abstract': request.POST.get('abstract', '').strip(),
            'authors': request.POST.get('authors', '').strip(),
            'source': request.POST.get('source', '').strip(),
            'resource_type': request.POST.get('resource_type', ''),
            'status': request.POST.get('status', 'draft'),
            'doi': request.POST.get('doi', '').strip(),
            'external_url': request.POST.get('external_url', '').strip(),
            'category_id': to_object_id(request.POST.get('category_id', '')) if request.POST.get('category_id') else None,
        }

        if not data['title']:
            context['errors']['title'] = 'Title is required.'

        # Handle file upload (replace existing)
        file_path = _handle_file_upload(request)
        if file_path:
            data['file_path'] = file_path

        # Handle publish transition
        was_draft = resource.get('status') == 'draft'
        if data['status'] == 'published' and was_draft:
            data['published_at'] = now_utc()

        if not context['errors']:
            ResourceRepository.update_by_id(resource_id, data)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'update_resource',
                'resource', resource_id, data['title']
            )
            return redirect('dashboard:resources_list')

        context['resource'] = {**resource, **data}

    return render(request, 'dashboard/resource_form.html', context)


@admin_required
def resource_delete(request, resource_id):
    if request.method == 'POST':
        resource = ResourceRepository.find_by_id(resource_id)
        if resource:
            ResourceRepository.delete_by_id(resource_id)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'delete_resource',
                'resource', resource_id, resource.get('title', '')
            )
    return redirect('dashboard:resources_list')


# ─── Articles CRUD ──────────────────────────────────────────
@admin_required
def articles_list(request):
    status = request.GET.get('status', '')
    q = request.GET.get('q', '').strip()
    query = {}
    if status:
        query['status'] = status
    if q:
        query['title'] = {'$regex': q, '$options': 'i'}

    total = ArticleRepository.count(query)
    page, skip, total_pages, page_range = _paginate(request, total)
    articles = ArticleRepository.find_many(query, sort=[('updated_at', -1)], skip=skip, limit=PER_PAGE)

    context = {
        'admin_nav': 'articles',
        'articles': articles,
        'total': total,
        'q': q,
        'selected_status': status,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'dashboard/articles_list.html', context)


@admin_required
def article_create(request):
    categories = CategoryRepository.all_sorted()
    context = {'admin_nav': 'articles', 'categories': categories, 'errors': {}, 'article': {}}

    if request.method == 'POST':
        data = {
            'title': request.POST.get('title', '').strip(),
            'summary': request.POST.get('summary', '').strip(),
            'body': request.POST.get('body', '').strip(),
            'author': request.POST.get('author', '').strip(),
            'status': request.POST.get('status', 'draft'),
            'category_id': to_object_id(request.POST.get('category_id', '')) if request.POST.get('category_id') else None,
        }

        if not data['title']:
            context['errors']['title'] = 'Title is required.'

        file_path = _handle_file_upload(request, 'image')
        if file_path:
            data['image_path'] = file_path

        if not context['errors']:
            if data['status'] == 'published':
                data['published_at'] = now_utc()
            doc_id = ArticleRepository.insert(data)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'create_article',
                'article', str(doc_id), data['title']
            )
            return redirect('dashboard:articles_list')

        context['article'] = data

    return render(request, 'dashboard/article_form.html', context)


@admin_required
def article_edit(request, article_id):
    article = ArticleRepository.find_by_id(article_id)
    if not article:
        raise Http404

    categories = CategoryRepository.all_sorted()
    context = {'admin_nav': 'articles', 'categories': categories, 'errors': {}, 'article': article, 'editing': True}

    if request.method == 'POST':
        data = {
            'title': request.POST.get('title', '').strip(),
            'summary': request.POST.get('summary', '').strip(),
            'body': request.POST.get('body', '').strip(),
            'author': request.POST.get('author', '').strip(),
            'status': request.POST.get('status', 'draft'),
            'category_id': to_object_id(request.POST.get('category_id', '')) if request.POST.get('category_id') else None,
        }

        if not data['title']:
            context['errors']['title'] = 'Title is required.'

        file_path = _handle_file_upload(request, 'image')
        if file_path:
            data['image_path'] = file_path

        was_draft = article.get('status') == 'draft'
        if data['status'] == 'published' and was_draft:
            data['published_at'] = now_utc()

        if not context['errors']:
            ArticleRepository.update_by_id(article_id, data)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'update_article',
                'article', article_id, data['title']
            )
            return redirect('dashboard:articles_list')

        context['article'] = {**article, **data}

    return render(request, 'dashboard/article_form.html', context)


@admin_required
def article_delete(request, article_id):
    if request.method == 'POST':
        article = ArticleRepository.find_by_id(article_id)
        if article:
            ArticleRepository.delete_by_id(article_id)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'delete_article',
                'article', article_id, article.get('title', '')
            )
    return redirect('dashboard:articles_list')


# ─── Media CRUD ──────────────────────────────────────────
@admin_required
def media_list(request):
    q = request.GET.get('q', '').strip()
    query = {}
    if q:
        query['title'] = {'$regex': q, '$options': 'i'}

    total = MediaAssetRepository.count(query)
    page, skip, total_pages, page_range = _paginate(request, total)
    media = MediaAssetRepository.find_many(query, sort=[('created_at', -1)], skip=skip, limit=PER_PAGE)

    # Format media items with normalized thumbnails for dashboard display
    for item in media:
        thumb = item.get('thumbnail_path') or item.get('file_path') or ''
        if thumb.startswith('http://') or thumb.startswith('https://') or thumb.startswith('/'):
            item['thumbnail_url'] = thumb
        elif thumb:
            item['thumbnail_url'] = static(thumb)
        else:
            item['thumbnail_url'] = static('images/hero-panorama.png')

    context = {
        'admin_nav': 'media',
        'media_items': media,
        'total': total,
        'q': q,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'dashboard/media_list.html', context)


@admin_required
def media_create(request):
    categories = CategoryRepository.all_sorted()
    context = {'admin_nav': 'media', 'categories': categories, 'errors': {}, 'item': {}}

    if request.method == 'POST':
        data = {
            'title': request.POST.get('title', '').strip(),
            'caption': request.POST.get('caption', '').strip(),
            'alt_text': request.POST.get('alt_text', '').strip(),
            'media_type': request.POST.get('media_type', 'photograph'),
            'creator': request.POST.get('creator', '').strip(),
            'source': request.POST.get('source', '').strip(),
            'license': request.POST.get('license', '').strip(),
            'status': request.POST.get('status', 'published'),
            'category_id': to_object_id(request.POST.get('category_id', '')) if request.POST.get('category_id') else None,
        }

        if not data['title']:
            context['errors']['title'] = 'Title is required.'

        file_path = _handle_file_upload(request)
        if file_path:
            data['file_path'] = file_path
        elif not context['errors']:
            context['errors']['file'] = 'A file is required for new media assets.'

        if not context['errors']:
            doc_id = MediaAssetRepository.insert(data)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'create_media',
                'media', str(doc_id), data['title']
            )
            return redirect('dashboard:media_list')

        context['item'] = data

    return render(request, 'dashboard/media_form.html', context)


@admin_required
def media_edit(request, media_id):
    item = MediaAssetRepository.find_by_id(media_id)
    if not item:
        raise Http404

    categories = CategoryRepository.all_sorted()
    context = {'admin_nav': 'media', 'categories': categories, 'errors': {}, 'item': item, 'editing': True}

    if request.method == 'POST':
        data = {
            'title': request.POST.get('title', '').strip(),
            'caption': request.POST.get('caption', '').strip(),
            'alt_text': request.POST.get('alt_text', '').strip(),
            'media_type': request.POST.get('media_type', 'photograph'),
            'creator': request.POST.get('creator', '').strip(),
            'source': request.POST.get('source', '').strip(),
            'license': request.POST.get('license', '').strip(),
            'status': request.POST.get('status', 'published'),
            'category_id': to_object_id(request.POST.get('category_id', '')) if request.POST.get('category_id') else None,
        }

        if not data['title']:
            context['errors']['title'] = 'Title is required.'

        file_path = _handle_file_upload(request)
        if file_path:
            data['file_path'] = file_path

        if not context['errors']:
            MediaAssetRepository.update_by_id(media_id, data)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'update_media',
                'media', media_id, data['title']
            )
            return redirect('dashboard:media_list')

        context['item'] = {**item, **data}

    return render(request, 'dashboard/media_form.html', context)


@admin_required
def media_delete(request, media_id):
    if request.method == 'POST':
        item = MediaAssetRepository.find_by_id(media_id)
        if item:
            MediaAssetRepository.delete_by_id(media_id)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'delete_media',
                'media', media_id, item.get('title', '')
            )
    return redirect('dashboard:media_list')


# ─── News CRUD ──────────────────────────────────────────
@admin_required
def news_list(request):
    q = request.GET.get('q', '').strip()
    query = {}
    if q:
        query['title'] = {'$regex': q, '$options': 'i'}

    total = NewsRepository.count(query)
    page, skip, total_pages, page_range = _paginate(request, total)
    news = NewsRepository.find_many(query, sort=[('updated_at', -1)], skip=skip, limit=PER_PAGE)

    context = {
        'admin_nav': 'news',
        'news_items': news,
        'total': total,
        'q': q,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'dashboard/news_list.html', context)


@admin_required
def news_create(request):
    context = {'admin_nav': 'news', 'errors': {}, 'item': {}}

    if request.method == 'POST':
        data = {
            'title': request.POST.get('title', '').strip(),
            'summary': request.POST.get('summary', '').strip(),
            'body': request.POST.get('body', '').strip(),
            'news_type': request.POST.get('news_type', 'announcement'),
            'source': request.POST.get('source', '').strip(),
            'status': request.POST.get('status', 'draft'),
        }

        if not data['title']:
            context['errors']['title'] = 'Title is required.'

        file_path = _handle_file_upload(request, 'image')
        if file_path:
            data['image_path'] = file_path

        if not context['errors']:
            if data['status'] == 'published':
                data['published_at'] = now_utc()
            doc_id = NewsRepository.insert(data)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'create_news',
                'news', str(doc_id), data['title']
            )
            return redirect('dashboard:news_list')

        context['item'] = data

    return render(request, 'dashboard/news_form.html', context)


@admin_required
def news_edit(request, news_id):
    item = NewsRepository.find_by_id(news_id)
    if not item:
        raise Http404

    context = {'admin_nav': 'news', 'errors': {}, 'item': item, 'editing': True}

    if request.method == 'POST':
        data = {
            'title': request.POST.get('title', '').strip(),
            'summary': request.POST.get('summary', '').strip(),
            'body': request.POST.get('body', '').strip(),
            'news_type': request.POST.get('news_type', 'announcement'),
            'source': request.POST.get('source', '').strip(),
            'status': request.POST.get('status', 'draft'),
        }

        if not data['title']:
            context['errors']['title'] = 'Title is required.'

        file_path = _handle_file_upload(request, 'image')
        if file_path:
            data['image_path'] = file_path

        was_draft = item.get('status') == 'draft'
        if data['status'] == 'published' and was_draft:
            data['published_at'] = now_utc()

        if not context['errors']:
            NewsRepository.update_by_id(news_id, data)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'update_news',
                'news', news_id, data['title']
            )
            return redirect('dashboard:news_list')

        context['item'] = {**item, **data}

    return render(request, 'dashboard/news_form.html', context)


@admin_required
def news_delete(request, news_id):
    if request.method == 'POST':
        item = NewsRepository.find_by_id(news_id)
        if item:
            NewsRepository.delete_by_id(news_id)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'delete_news',
                'news', news_id, item.get('title', '')
            )
    return redirect('dashboard:news_list')


# ─── Categories ──────────────────────────────────────────
@admin_required
def categories_list(request):
    categories = CategoryRepository.all_sorted()
    context = {'admin_nav': 'categories', 'categories': categories}

    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'create':
            name = request.POST.get('name', '').strip()
            slug = request.POST.get('slug', '').strip().lower().replace(' ', '-')
            description = request.POST.get('description', '').strip()
            if name and slug:
                CategoryRepository.insert({'name': name, 'slug': slug, 'description': description})
                AuditLogRepository.log_action(str(request.current_user['_id']), 'create_category', 'category', details=name)
                return redirect('dashboard:categories_list')
        elif action == 'delete':
            cat_id = request.POST.get('category_id', '')
            if cat_id:
                CategoryRepository.delete_by_id(cat_id)
                AuditLogRepository.log_action(str(request.current_user['_id']), 'delete_category', 'category', cat_id)
                return redirect('dashboard:categories_list')

    return render(request, 'dashboard/categories.html', context)


# ─── Users ──────────────────────────────────────────
@admin_required
def users_list(request):
    q = request.GET.get('q', '').strip()
    query = {}
    if q:
        query['$or'] = [
            {'username': {'$regex': q, '$options': 'i'}},
            {'email': {'$regex': q, '$options': 'i'}},
        ]

    total = UserRepository.count(query)
    page, skip, total_pages, page_range = _paginate(request, total)
    users = UserRepository.find_many(query, sort=[('created_at', -1)], skip=skip, limit=PER_PAGE)

    context = {
        'admin_nav': 'users',
        'users': users,
        'total': total,
        'q': q,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'dashboard/users_list.html', context)


# ─── Feedback & Contact Inquiries ──────────────────────────
@admin_required
def feedback_list(request):
    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip().lower()
    status = request.GET.get('status', '').strip().lower()

    # Handle deletion / status update if requested by admin
    if request.method == 'POST':
        action = request.POST.get('action')
        item_id = request.POST.get('item_id')
        if action == 'delete' and item_id:
            FeedbackRepository.delete_by_id(item_id)
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'delete_inquiry',
                'feedback', item_id
            )
            return redirect('dashboard:feedback_list')
        elif action == 'mark_resolved' and item_id:
            FeedbackRepository.update_by_id(item_id, {'status': 'resolved'})
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'resolve_inquiry',
                'feedback', item_id
            )
            return redirect('dashboard:feedback_list')
        elif action == 'mark_pending' and item_id:
            FeedbackRepository.update_by_id(item_id, {'status': 'pending'})
            AuditLogRepository.log_action(
                str(request.current_user['_id']), 'reopen_inquiry',
                'feedback', item_id
            )
            return redirect('dashboard:feedback_list')

    total = FeedbackRepository.count_submissions(
        query=q or None,
        category=category or None,
        status=status or None
    )
    page, skip, total_pages, page_range = _paginate(request, total)
    items = FeedbackRepository.search_submissions(
        query=q or None,
        category=category or None,
        status=status or None,
        skip=skip,
        limit=PER_PAGE
    )

    context = {
        'admin_nav': 'feedback',
        'items': items,
        'total': total,
        'q': q,
        'selected_category': category,
        'selected_status': status,
        'categories': FeedbackRepository.CATEGORIES,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'dashboard/feedback.html', context)


# ─── Audit Log ──────────────────────────────────────────
@admin_required
def audit_log(request):
    total = AuditLogRepository.count()
    page, skip, total_pages, page_range = _paginate(request, total)
    entries = AuditLogRepository.find_many(sort=[('timestamp', -1)], skip=skip, limit=PER_PAGE)

    context = {
        'admin_nav': 'audit',
        'entries': entries,
        'total': total,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'dashboard/audit_log.html', context)


# ─── Settings / Bootstrap ──────────────────────────────────────────
@admin_required
def settings_view(request):
    context = {'admin_nav': 'settings', 'flash_messages': []}

    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'cleanup_sessions':
            from database.repositories.sessions import SessionRepository
            deleted = SessionRepository.cleanup_expired()
            context['flash_messages'].append({'type': 'success', 'text': f'Cleaned up {deleted} expired sessions.'})

    return render(request, 'dashboard/settings.html', context)
