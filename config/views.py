"""
Root configuration views and HTTP error handlers.
"""
from django.shortcuts import render
from django.http import JsonResponse


def health_check(request):
    """Health check endpoint for deployment monitoring."""
    return JsonResponse({'status': 'ok', 'app': 'polar-science-portal'})


def handler404(request, exception=None):
    """Custom 404 handler."""
    return render(request, 'errors/404.html', status=404)


def handler500(request):
    """Custom 500 handler."""
    return render(request, 'errors/500.html', status=500)
