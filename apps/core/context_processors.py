"""
Global template context processor.
Provides current_user and site-wide context to all templates.
"""


def global_context(request):
    return {
        'current_user': getattr(request, 'current_user', None),
        'site_name': 'Polar Science Portal',
        'site_tagline': 'Field Notes from the Edge of the World',
    }
