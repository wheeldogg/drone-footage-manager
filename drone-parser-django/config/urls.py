"""
URL configuration for Drone Content Management System.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.core import views as apps_core_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', apps_core_views.home, name='home'),
    path('about/', apps_core_views.about, name='about'),
    path('contact/', apps_core_views.contact, name='contact'),
    path('living-frames/', apps_core_views.living_frames, name='living-frames'),
    path('frame-player/', apps_core_views.frame_player, name='frame-player'),

    # Auth URLs
    path('accounts/', include('django.contrib.auth.urls')),

    # App URLs
    path('sessions/', include('apps.sessions.urls')),
    path('backups/', include('apps.backups.urls')),
    path('gallery/', include('apps.gallery.urls')),

    # API URLs
    path('api/', include('config.api_urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Custom error handlers
handler404 = 'apps.core.views.custom_404'
handler500 = 'apps.core.views.custom_500'
