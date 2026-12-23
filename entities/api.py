from django.db.models import Count, Max, Q
from django.utils import timezone
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from common.ordering import AliasOrderingFilter
from events.models import Event
from events.serializers import EventSerializer
from .models import Entity
from .serializers import EntitySerializer


class EntityViewSet(viewsets.ModelViewSet):
    """The user's entities. ?trash=1 lists soft-deleted ones; DELETE on a trashed item removes it for good."""
    serializer_class = EntitySerializer
    lookup_field = 'uuid'
    filter_backends = [filters.SearchFilter, AliasOrderingFilter]
    search_fields = ['EntityName', 'Comments', 'category']
    ordering_aliases = {'name': 'EntityName', 'created': 'CreatedDate', 'updated': 'UpdatedDate',
                       'event_count': 'event_count', 'last_event': 'last_event_date'}
    ordering = ['EntityName']

    def get_queryset(self):
        qs = Entity.objects.filter(user=self.request.user)
        if self.action == 'list':
            trash = self.request.query_params.get('trash') == '1'
            qs = qs.filter(deleted_at__isnull=not trash)
        elif self.action not in ('restore', 'destroy'):
            qs = qs.filter(deleted_at__isnull=True)
        live_events = Q(events__deleted_at__isnull=True)
        qs = qs.annotate(event_count=Count('events', filter=live_events, distinct=True),
                         last_event_date=Max('events__EventDate', filter=live_events))
        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(category__iexact=category)
        return qs

    def destroy(self, request, *args, **kwargs):
        entity = self.get_object()
        if entity.deleted_at:
            entity.delete()
        else:
            entity.deleted_at = timezone.now()
            entity.save(update_fields=['deleted_at'])
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'])
    def restore(self, request, uuid=None):
        entity = self.get_object()
        entity.deleted_at = None
        entity.save(update_fields=['deleted_at'])
        return Response(self.get_serializer(self.get_queryset().get(pk=entity.pk)).data)

    @action(detail=False, methods=['get'])
    def categories(self, request):
        names = (Entity.objects.filter(user=request.user, deleted_at__isnull=True)
                 .exclude(category='').order_by('category').values_list('category', flat=True).distinct())
        return Response(list(names))

    @action(detail=True, methods=['get'])
    def events(self, request, uuid=None):
        entity = self.get_object()
        qs = (Event.objects.filter(entity=entity, deleted_at__isnull=True)
              .prefetch_related('tags', 'images').select_related('entity').order_by('-EventDate', '-id'))
        page = self.paginate_queryset(qs)
        return self.get_paginated_response(EventSerializer(page, many=True, context={'request': request}).data)
