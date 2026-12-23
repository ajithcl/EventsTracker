from django.urls import include, path
from rest_framework.routers import DefaultRouter

from entities.api import EntityViewSet
from events.api import EventViewSet, TagViewSet, dashboard

router = DefaultRouter()
router.register('entities', EntityViewSet, basename='entity')
router.register('events', EventViewSet, basename='event')
router.register('tags', TagViewSet, basename='tag')

urlpatterns = [
    path('auth/', include('accounts.urls')),
    path('dashboard/', dashboard),
    path('', include(router.urls)),
]
