"""
Repository views — knowledge repository search, browse, and detail pages.
"""
import math
from django.shortcuts import render, redirect
from django.http import Http404
from database.repositories.content import ResourceRepository, CategoryRepository, BookmarkRepository
from database.repositories.base import to_object_id
from accounts.decorators import login_required
import logging

logger = logging.getLogger('polar')

PER_PAGE = 40


def _paginate(request, total):
    """Extract page number from request and compute pagination context."""
    try:
        page = max(1, int(request.GET.get('page', 1)))
    except (ValueError, TypeError):
        page = 1
    total_pages = max(1, math.ceil(total / PER_PAGE))
    page = min(page, total_pages)
    skip = (page - 1) * PER_PAGE

    # Build page range with ellipsis
    page_range = []
    for p in range(1, total_pages + 1):
        if p == 1 or p == total_pages or abs(p - page) <= 2:
            page_range.append(p)
        elif page_range and page_range[-1] != '...':
            page_range.append('...')

    return page, skip, total_pages, page_range


@login_required
def repository_list(request):
    """Knowledge repository listing with search, filters, and pagination."""
    q = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    resource_type = request.GET.get('type', '')

    cat_oid = to_object_id(category_id) if category_id else None

    try:
        # Count and fetch
        if q:
            total = ResourceRepository.search_count_published(q, category_id=cat_oid, resource_type=resource_type or None)
        else:
            total = ResourceRepository.count_published(category_id=cat_oid, resource_type=resource_type or None)

        page, skip, total_pages, page_range = _paginate(request, total)

        if q:
            resources = ResourceRepository.search_published(q, skip=skip, limit=PER_PAGE, category_id=cat_oid, resource_type=resource_type or None)
        else:
            resources = ResourceRepository.published(skip=skip, limit=PER_PAGE, category_id=cat_oid, resource_type=resource_type or None)

        categories = CategoryRepository.all_sorted()
    except Exception as e:
        logger.warning("Database unavailable loading repository resources: %s", e)
        from outreach.views import REAL_ARCTIC_RESOURCES
        all_res = [dict(r) for r in REAL_ARCTIC_RESOURCES]
        if q:
            q_lower = q.lower()
            all_res = [r for r in all_res if q_lower in r.get('title', '').lower() or q_lower in r.get('abstract', '').lower()]
        if resource_type:
            all_res = [r for r in all_res if r.get('resource_type') == resource_type]
        total = len(all_res)
        page, skip, total_pages, page_range = _paginate(request, total)
        resources = all_res[skip:skip+PER_PAGE]
        categories = []

    default_images = [
        'images/resources/ds-01-cryosat-ice.jpg',
        'images/resources/pr-01-methane-flux.jpg',
        'images/resources/rp-01-arctic-climate.jpg',
        'images/resources/fg-01-polar-fieldwork.jpg',
    ]

    for idx, r in enumerate(resources):
        # Format display type & tag class
        rtype = (r.get('resource_type') or 'dataset').lower()
        if rtype == 'dataset':
            r['display_type'] = 'DATASET'
            r['tag_class'] = 'bg-blue-50 text-blue-700 dark:bg-blue-950/60 dark:text-blue-300'
            r['filter_type'] = 'dataset'
        elif rtype in ('paper', 'research_paper', 'publication'):
            r['display_type'] = 'PAPER'
            r['tag_class'] = 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300'
            r['filter_type'] = 'paper'
        elif rtype == 'report':
            r['display_type'] = 'REPORT'
            r['tag_class'] = 'bg-amber-50 text-amber-700 dark:bg-amber-950/60 dark:text-amber-300'
            r['filter_type'] = 'report'
        elif rtype in ('field_guide', 'protocol', 'educational'):
            r['display_type'] = 'FIELD GUIDE'
            r['tag_class'] = 'bg-purple-50 text-purple-700 dark:bg-purple-950/60 dark:text-purple-300'
            r['filter_type'] = 'field_guide'
        else:
            r['display_type'] = rtype.upper()
            r['tag_class'] = 'bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300'
            r['filter_type'] = 'dataset'

        # Published date string YYYY-MM-DD
        pub_at = str(r.get('published_at') or r.get('created_at') or '')
        r['display_date'] = pub_at[:10] if len(pub_at) >= 10 else '2026-03-28'

        # File size and format parsing
        raw_size = r.get('file_size') or '5.0 MB (PDF)'
        if '(' in raw_size and ')' in raw_size:
            r['file_size_display'] = raw_size.split('(')[0].strip()
            r['file_format_display'] = raw_size.split('(')[1].split(')')[0].strip()
        else:
            r['file_size_display'] = raw_size
            r['file_format_display'] = r.get('file_format') or 'PDF'

        # Summary / abstract
        r['summary'] = r.get('abstract') or r.get('description') or ''

        # Normalize image path (handle legacy 'img/' or '/static/img/' from DB)
        img = r.get('image') or default_images[idx % len(default_images)]
        if img.startswith('/static/'):
            img = img[len('/static/'):]
        if img.startswith('img/'):
            img = 'images/' + img[len('img/'):]
        r['image'] = img

    context = {
        'active_nav': 'repository',
        'resources': resources,
        'categories': categories,
        'total': total,
        'q': q,
        'selected_category': category_id,
        'selected_type': resource_type,
        'resource_types': ResourceRepository.TYPES,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'repository/list.html', context)


@login_required
def resource_detail(request, resource_id):
    """Single research resource detail page."""
    resource = ResourceRepository.find_by_id(resource_id)
    if not resource or resource.get('status') != 'published':
        raise Http404("Resource not found")

    # Check bookmark status for logged-in users
    is_bookmarked = False
    if request.current_user:
        is_bookmarked = BookmarkRepository.is_bookmarked(request.current_user['_id'], resource['_id'])

    # Get category name
    category = None
    if resource.get('category_id'):
        category = CategoryRepository.find_by_id(resource['category_id'])

    context = {
        'active_nav': 'repository',
        'resource': resource,
        'category': category,
        'is_bookmarked': is_bookmarked,
    }
    return render(request, 'repository/detail.html', context)


@login_required
def toggle_bookmark(request, resource_id):
    """Toggle bookmark on a resource (POST only)."""
    if request.method != 'POST':
        return redirect('repository:detail', resource_id=resource_id)
    resource = ResourceRepository.find_by_id(resource_id)
    if not resource:
        raise Http404
    BookmarkRepository.toggle(request.current_user['_id'], resource['_id'], 'resource')
    return redirect('repository:detail', resource_id=resource_id)
