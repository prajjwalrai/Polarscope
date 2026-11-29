"""
Core views — homepage and site-wide pages.
"""
import logging
from django.shortcuts import render
from database.repositories.content import (
    ResourceRepository, ArticleRepository, NewsRepository,
    MediaAssetRepository, CategoryRepository
)

logger = logging.getLogger('polar')


from accounts.decorators import login_required


def homepage(request):
    """
    Editorial homepage with featured content, search, recent resources,
    articles, media, and news.
    """
    context = {
        'active_nav': 'home',
    }

    try:
        context['recent_resources'] = ResourceRepository.recent_published(limit=4)
        context['recent_articles'] = ArticleRepository.recent_published(limit=3)
        context['recent_news'] = NewsRepository.recent_published(limit=4)
        context['recent_media'] = MediaAssetRepository.recent_published(limit=4)
        context['categories'] = CategoryRepository.all_sorted()
        context['total_resources'] = ResourceRepository.count_published()
        context['total_articles'] = ArticleRepository.count_published()
        context['total_media'] = MediaAssetRepository.count_published()
    except Exception as e:
        logger.warning("Error loading homepage data: %s", e)
        # Graceful degradation — page still renders with empty states
        context.setdefault('recent_resources', [])
        context.setdefault('recent_articles', [])
        context.setdefault('recent_news', [])
        context.setdefault('recent_media', [])
        context.setdefault('categories', [])
        context.setdefault('total_resources', 0)
        context.setdefault('total_articles', 0)
        context.setdefault('total_media', 0)

    return render(request, 'core/homepage.html', context)


@login_required
def about(request):
    """About Polar Scope and its purpose."""
    return render(request, 'core/about.html', {
        'active_nav': 'about',
    })


def contact(request):
    """
    Contact Us view — allows researchers, students, educators, and the public
    to get in touch with the Polar Scope outreach coordination team.
    Handles inquiries for research collaboration, data access, education,
    resource contribution, technical support, and platform feedback.
    Submissions are stored in MongoDB via FeedbackRepository.
    """
    from database.repositories.content import FeedbackRepository

    categories = FeedbackRepository.CATEGORIES
    valid_category_keys = {cat[0] for cat in categories}

    context = {
        'active_nav': 'contact',
        'categories': categories,
        'errors': {},
        'success': False,
        'form_data': {},
    }

    # Pre-fill name and email if user is signed in
    if request.current_user:
        context['form_data']['name'] = request.current_user.get('display_name') or request.current_user.get('username') or ''
        context['form_data']['email'] = request.current_user.get('email', '')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        organization = request.POST.get('organization', '').strip()
        category = request.POST.get('category', 'collaboration').strip().lower()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        form_data = {
            'name': name,
            'email': email,
            'organization': organization,
            'category': category,
            'subject': subject,
            'message': message,
        }
        context['form_data'] = form_data

        # Form Validation
        if not name or len(name) < 2:
            context['errors']['name'] = 'Please enter your full name (at least 2 characters).'

        if not email or '@' not in email or '.' not in email.split('@')[-1]:
            context['errors']['email'] = 'Please provide a valid email address.'

        if category not in valid_category_keys:
            category = 'collaboration'

        if not subject or len(subject) < 3:
            context['errors']['subject'] = 'Please provide a subject line (at least 3 characters).'

        if not message or len(message) < 10:
            context['errors']['message'] = 'Please enter your message (at least 10 characters).'

        if not context['errors']:
            try:
                user_id = request.current_user.get('_id') if request.current_user else None
                FeedbackRepository.create_submission(
                    name=name,
                    email=email,
                    subject=subject,
                    message=message,
                    category=category,
                    organization=organization,
                    user_id=user_id,
                )
                context['success'] = True
                context['form_data'] = {}  # Clear form on successful submission
            except Exception as e:
                logger.error("Error saving contact submission: %s", e)
                context['errors']['general'] = 'An unexpected error occurred while sending your message. Please try again.'

    return render(request, 'core/contact.html', context)


def custom_404(request, exception=None):
    """Render custom 404 error page."""
    return render(request, 'errors/404.html', status=404)


def custom_500(request):
    """Render custom 500 error page."""
    return render(request, 'errors/500.html', status=500)
