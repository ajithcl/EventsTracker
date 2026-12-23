from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve
from drf_spectacular.views import SpectacularAPIView

from .views import spa

urlpatterns = [
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/v1/', include('EventsTracker.api_urls')),
    path('admin/', admin.site.urls),
    # Built React app: hashed assets, favicon, then index.html for every other path.
    re_path(r'^assets/(?P<path>.*)$', serve, {'document_root': settings.FRONTEND_DIST / 'assets'}),
    path('favicon.svg', serve, {'document_root': settings.FRONTEND_DIST, 'path': 'favicon.svg'}),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) + [
    re_path(r'^(?!api/|admin/|media/|static/).*$', spa),
]
