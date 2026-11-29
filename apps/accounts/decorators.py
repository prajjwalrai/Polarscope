"""
Authentication decorators for view protection.
"""
from functools import wraps
from urllib.parse import quote
from django.http import HttpResponseRedirect


def login_required(view_func):
    """
    Redirect unauthenticated visitors to login with a friendly message
    and secure return URL parameter.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not getattr(request, 'current_user', None):
            safe_path = quote(request.get_full_path())
            return HttpResponseRedirect(f'/accounts/login/?next={safe_path}&required=1')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """
    Restrict views strictly to authenticated platform administrators.
    Redirect unauthenticated guests to login, and reject non-admin users with 403 Forbidden.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not getattr(request, 'current_user', None):
            safe_path = quote(request.get_full_path())
            return HttpResponseRedirect(f'/accounts/login/?next={safe_path}&required=1')
        if request.current_user.get('role') != 'admin':
            from django.http import HttpResponseForbidden
            return HttpResponseForbidden('Access denied: Administrator privileges required.')
        return view_func(request, *args, **kwargs)
    return wrapper
