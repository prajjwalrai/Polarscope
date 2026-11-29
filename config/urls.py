"""
Root URL configuration for Polar Science Portal.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include

urlpatterns = [
    path('', include('apps.core.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('repository/', include('apps.repository.urls')),
    path('explore/', include('apps.outreach.urls')),
    path('media-archive/', include('apps.media_gallery.urls')),
    path('news/', include('apps.news.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = 'apps.core.views.custom_404'
handler500 = 'apps.core.views.custom_500'
