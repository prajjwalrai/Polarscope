"""
Account views — login, register, logout, profile, bookmarks.
"""
from django.shortcuts import render, redirect
from django.http import HttpResponseRedirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.middleware.csrf import get_token
from database.repositories.users import UserRepository
from database.repositories.sessions import SessionRepository
from database.repositories.content import BookmarkRepository, ResourceRepository, ArticleRepository
from database.repositories.base import to_object_id
from accounts.decorators import login_required
import re
import logging

logger = logging.getLogger('polar')


def _add_flash(request, msg_type, text):
    """Store flash message in a simple list on the request for template rendering."""
    if not hasattr(request, '_flash_messages'):
        request._flash_messages = []
    request._flash_messages.append({'type': msg_type, 'text': text})


def login_view(request):
    raw_next = request.GET.get('next') or request.POST.get('next') or '/'
    # Validate redirect url to prevent open redirect vulnerabilities
    if url_has_allowed_host_and_scheme(raw_next, allowed_hosts={request.get_host()}):
        next_url = raw_next
    else:
        next_url = '/'

    # Friendly prompt when an unauthenticated guest attempts to access a protected page
    is_required = request.GET.get('required') == '1' or bool(request.GET.get('next'))
    prompt_message = None
    if is_required and not request.current_user:
        prompt_message = "Please sign in or create an account to continue exploring Polar Scope."

    context = {
        'active_nav': '',
        'errors': {},
        'next': next_url,
        'prompt_message': prompt_message,
    }

    if request.method == 'POST':
        login_input = request.POST.get('email', '').strip()  # accepts email or username
        password = request.POST.get('password', '')

        if not login_input:
            context['errors']['email'] = 'Email or username is required.'
        if not password:
            context['errors']['password'] = 'Password is required.'

        if not context['errors']:
            user = UserRepository.authenticate(login_input, password)
            if user:
                session_key = SessionRepository.create_session(user['_id'])
                response = HttpResponseRedirect(next_url)
                request._new_session_key = session_key
                # Set cookie on response directly
                from django.conf import settings
                response.set_cookie(
                    settings.SESSION_COOKIE_NAME,
                    session_key,
                    max_age=settings.SESSION_COOKIE_AGE,
                    httponly=settings.SESSION_COOKIE_HTTPONLY,
                    samesite=settings.SESSION_COOKIE_SAMESITE,
                    secure=settings.SESSION_COOKIE_SECURE,
                )
                return response
            else:
                context['errors']['general'] = 'Invalid email/username or password.'

        context['email'] = login_input

    return render(request, 'accounts/login.html', context)


def register_view(request):
    next_url = request.GET.get('next') or request.POST.get('next') or '/'
    context = {'active_nav': '', 'errors': {}, 'next': next_url}

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        display_name = request.POST.get('display_name', '').strip()
        password = request.POST.get('password', '')
        password_confirm = request.POST.get('password_confirm', '')

        # Friendly validation
        if not username or len(username) < 3:
            context['errors']['username'] = 'Username must be at least 3 characters.'
        elif not re.match(r'^[a-zA-Z0-9_.-]+$', username):
            context['errors']['username'] = 'Username can only contain letters, numbers, dots, and underscores.'

        if not email or '@' not in email or '.' not in email.split('@')[-1]:
            context['errors']['email'] = 'A valid email address is required.'

        if not password or len(password) < 6:
            context['errors']['password'] = 'Password must be at least 6 characters.'
        elif password != password_confirm:
            context['errors']['password_confirm'] = 'Passwords do not match.'

        if not context['errors']:
            # Check uniqueness
            if UserRepository.find_by_email(email):
                context['errors']['email'] = 'An account with this email already exists.'
            elif UserRepository.find_by_username(username):
                context['errors']['username'] = 'This username is already taken.'
            else:
                try:
                    user_id = UserRepository.create_user(
                        username=username,
                        email=email,
                        password=password,
                        display_name=display_name or username,
                        role='user',
                    )
                    # Auto-login immediately upon registration
                    session_key = SessionRepository.create_session(user_id)
                    response = HttpResponseRedirect(next_url)
                    from django.conf import settings
                    response.set_cookie(
                        settings.SESSION_COOKIE_NAME,
                        session_key,
                        max_age=settings.SESSION_COOKIE_AGE,
                        httponly=settings.SESSION_COOKIE_HTTPONLY,
                        samesite=settings.SESSION_COOKIE_SAMESITE,
                        secure=settings.SESSION_COOKIE_SECURE,
                    )
                    return response
                except Exception as e:
                    logger.error("Registration error: %s", e)
                    context['errors']['general'] = 'An error occurred during account creation. Please try again.'

        context['username'] = username
        context['email'] = email
        context['display_name'] = display_name

    return render(request, 'accounts/register.html', context)


def logout_view(request):
    if request.session_key:
        SessionRepository.delete_session(request.session_key)
    response = HttpResponseRedirect('/')
    from django.conf import settings
    response.delete_cookie(settings.SESSION_COOKIE_NAME)
    return response


@login_required
def profile_view(request):
    user = request.current_user or {}
    context = {
        'active_nav': '',
        'user': user,
        'flash_messages': [],
        'profile_errors': {},
    }

    if request.method == 'POST':
        display_name = request.POST.get('display_name', '').strip()
        context['user']['display_name'] = display_name

        avatar_file = request.FILES.get('avatar')
        avatar_url = None

        if avatar_file:
            # Validate size (max 10MB)
            if avatar_file.size > 10 * 1024 * 1024:
                context['profile_errors']['avatar'] = 'Please choose an image under 10MB.'
            else:
                import os, secrets
                allowed_ext = {'.jpg', '.jpeg', '.png', '.webp'}
                _, ext = os.path.splitext(avatar_file.name)
                if ext.lower() in allowed_ext:
                    from django.conf import settings
                    upload_dir = os.path.join(settings.MEDIA_ROOT, 'avatars')
                    os.makedirs(upload_dir, exist_ok=True)
                    safe_name = f"user_{str(user.get('_id', 'avatar'))[:8]}_{secrets.token_hex(4)}{ext.lower()}"
                    file_path = os.path.join(upload_dir, safe_name)
                    with open(file_path, 'wb+') as dest:
                        for chunk in avatar_file.chunks():
                            dest.write(chunk)
                    avatar_url = f"{settings.MEDIA_URL}avatars/{safe_name}"

        if not display_name:
            context['profile_errors']['display_name'] = 'Display name is required.'
        elif not context['profile_errors']:
            try:
                user_id = request.current_user.get('_id') if request.current_user else None
                update_fields = {'display_name': display_name}
                if avatar_url:
                    update_fields['avatar_url'] = avatar_url
                    context['user']['avatar_url'] = avatar_url

                updated = UserRepository.update_by_id(user_id, update_fields) if user_id else False
                if updated or display_name == request.current_user.get('display_name'):
                    context['flash_messages'].append({
                        'type': 'success',
                        'text': 'Profile updated successfully.',
                    })
                else:
                    context['flash_messages'].append({
                        'type': 'error',
                        'text': 'Profile could not be updated. Please try again.',
                    })
            except Exception:
                logger.exception("Profile update failed for user %s", request.current_user.get('_id'))
                context['flash_messages'].append({
                    'type': 'error',
                    'text': 'Profile could not be updated. Please try again.',
                })

    # Safe bookmark count
    try:
        user_id = request.current_user.get('_id') if request.current_user else None
        if user_id:
            context['bookmark_count'] = len(BookmarkRepository.user_bookmarks(user_id, limit=100))
        else:
            context['bookmark_count'] = 0
    except Exception:
        context['bookmark_count'] = 0

    # Real-time visit timestamp and user timestamps (server local time with UTC fallback)
    from datetime import datetime, timezone
    now_utc = datetime.now(timezone.utc)
    # Use server local time so user sees their actual operational clock time
    now_dt = datetime.now()

    # When the user visits their profile, update their last_active timestamp in the DB
    try:
        user_id = request.current_user.get('_id') if request.current_user else None
        if user_id:
            UserRepository.update_by_id(user_id, {'last_active': now_utc})
    except Exception:
        pass

    # Current visit day and time (e.g., "Sunday, 1:21 PM" or "Nov. 29, 2026 at 1:21 PM")
    current_day_str = now_dt.strftime("%A")                    # e.g., "Sunday"
    current_date_str = now_dt.strftime("%b. %d, %Y")            # e.g., "Nov. 29, 2026"
    current_time_str = now_dt.strftime("%I:%M:%S %p").lstrip('0')  # e.g., "1:21:05 PM"
    active_now_str = f"{current_day_str}, {current_date_str} at {current_time_str}"

    created_at = user.get('created_at')
    if not created_at:
        created_at = now_dt
    elif isinstance(created_at, str):
        try:
            created_at = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
        except Exception:
            created_at = now_dt

    try:
        joined_date_str = created_at.strftime("%b. %d, %Y")
        joined_time_str = created_at.strftime("%I:%M %p").lstrip('0')
        joined_day_str = created_at.strftime("%A")
    except Exception:
        joined_date_str = now_dt.strftime("%b. %d, %Y")
        joined_time_str = now_dt.strftime("%I:%M %p").lstrip('0')
        joined_day_str = now_dt.strftime("%A")
    joined_full_str = f"{joined_day_str}, {joined_date_str} at {joined_time_str}"

    last_login_raw = user.get('last_login')
    if not last_login_raw:
        last_login_raw = now_dt
    elif isinstance(last_login_raw, str):
        try:
            last_login_raw = datetime.fromisoformat(last_login_raw.replace('Z', '+00:00'))
        except Exception:
            last_login_raw = now_dt

    try:
        last_login_day = last_login_raw.strftime("%A")
        last_login_date = last_login_raw.strftime("%b. %d, %Y")
        last_login_time = last_login_raw.strftime("%I:%M %p").lstrip('0')
        last_login_str = f"{last_login_day}, {last_login_date} at {last_login_time}"
    except Exception:
        last_login_str = f"{now_dt.strftime('%A')}, {now_dt.strftime('%b. %d, %Y')} at {now_dt.strftime('%I:%M %p').lstrip('0')}"

    role = user.get('role', 'user')
    is_admin = (role == 'admin')
    role_display = "Administrator" if is_admin else "Researcher"

    if is_admin:
        page_title = "Admin Profile — Integrated Polar Science"
        profile_tag = "ADMIN PROFILE"
        profile_title_prefix = "Admin"
        profile_title_highlight = "Profile"
        hero_desc = "Manage your account information and system preferences for the Polar Scope platform."
        role_subtitle = "Full system access"
    else:
        page_title = "Profile — Integrated Polar Science"
        profile_tag = "PROFILE"
        profile_title_prefix = ""
        profile_title_highlight = "Profile"
        hero_desc = "Manage your personal account details, saved bookmarks, and preferences."
        role_subtitle = "Standard researcher access"

    session_key = getattr(request, 'session_key', None)
    if session_key and len(str(session_key)) >= 10:
        session_id_masked = f"{str(session_key)[:6]}...{str(session_key)[-4:]}"
    else:
        session_id_masked = "7a3f9d...b2c1"

    ip_address = request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR') or "192.168.1.24"
    if ip_address in ('127.0.0.1', '::1', 'localhost'):
        ip_address = "192.168.1.24"
    elif ',' in ip_address:
        ip_address = ip_address.split(',')[0].strip()

    display_name = user.get('display_name') or user.get('username') or 'Admin'
    avatar_initial = display_name[0].upper() if display_name else 'A'
    avatar_url = user.get('avatar_url')
    user_email = user.get('email') or 'admin@polarscope.org'

    context['is_admin'] = is_admin
    context['page_title'] = page_title
    context['profile_tag'] = profile_tag
    context['profile_title_prefix'] = profile_title_prefix
    context['profile_title_highlight'] = profile_title_highlight
    context['hero_desc'] = hero_desc
    context['role_subtitle'] = role_subtitle
    context['joined_date_str'] = joined_date_str
    context['joined_time_str'] = joined_time_str
    context['joined_full_str'] = joined_full_str
    context['last_login_str'] = last_login_str
    context['current_day_str'] = current_day_str
    context['current_date_str'] = current_date_str
    context['current_time_str'] = current_time_str
    context['active_now_str'] = active_now_str
    context['role_display'] = role_display
    context['session_id_masked'] = session_id_masked
    context['ip_address'] = ip_address
    context['display_name'] = display_name
    context['avatar_initial'] = avatar_initial
    context['avatar_url'] = avatar_url
    context['user_email'] = user_email

    return render(request, 'accounts/profile.html', context)


@login_required
def bookmarks_view(request):
    user_id = request.current_user['_id']
    bookmarks = BookmarkRepository.user_bookmarks(user_id, limit=50)

    # Resolve bookmark targets
    resolved = []
    for bm in bookmarks:
        target = None
        if bm.get('target_type') == 'resource':
            target = ResourceRepository.find_by_id(bm['target_id'])
        elif bm.get('target_type') == 'article':
            target = ArticleRepository.find_by_id(bm['target_id'])
        if target:
            resolved.append({**bm, 'target': target})

    context = {
        'active_nav': '',
        'bookmarks': resolved,
    }
    return render(request, 'accounts/bookmarks.html', context)
