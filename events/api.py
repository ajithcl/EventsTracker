import datetime

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Count, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from common.ordering import AliasOrderingFilter
from common.images import make_thumbnail, random_name, validate_image
from entities.models import Entity
from .models import Event, EventImage, Tag
from .serializers import EventImageSerializer, EventSerializer, TagSerializer

MAX_IMAGES_PER_EVENT = 10


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    lookup_field = 'uuid'
    parser_classes = [JSONParser, FormParser, MultiPartParser]
    filter_backends = [filters.SearchFilter, AliasOrderingFilter]
    search_fields = ['EventName', 'Comments', 'tags__name']
    ordering_aliases = {'date': 'EventDate', 'name': 'EventName', 'created': 'created_at'}
    ordering = ['-EventDate', '-id']

    def get_queryset(self):
        params = self.request.query_params
        qs = (Event.objects.filter(entity__user=self.request.user, entity__deleted_at__isnull=True)
              .select_related('entity').prefetch_related('tags', 'images'))
        if self.action == 'list':
            qs = qs.filter(deleted_at__isnull=params.get('trash') != '1')
        elif self.action not in ('restore', 'destroy'):
            qs = qs.filter(deleted_at__isnull=True)
        if params.get('entity'):
            qs = qs.filter(entity__uuid=params['entity'])
        if params.get('tag'):
            qs = qs.filter(tags__name__iexact=params['tag'])
        for key, lookup in (('date_from', 'EventDate__gte'), ('date_to', 'EventDate__lte')):
            if params.get(key):
                try:
                    qs = qs.filter(**{lookup: datetime.date.fromisoformat(params[key])})
                except ValueError:
                    raise ValidationError({key: 'Use YYYY-MM-DD.'})
        return qs.distinct()

    def list(self, request, *args, **kwargs):
        try:
            return super().list(request, *args, **kwargs)
        except (ValueError, DjangoValidationError):
            raise ValidationError({'detail': 'Invalid filter value.'})

    def destroy(self, request, *args, **kwargs):
        event = self.get_object()
        if event.deleted_at:
            event.delete()
        else:
            event.deleted_at = timezone.now()
            event.save(update_fields=['deleted_at'])
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'])
    def restore(self, request, uuid=None):
        event = self.get_object()
        event.deleted_at = None
        event.save(update_fields=['deleted_at'])
        return Response(self.get_serializer(event).data)

    @action(detail=True, methods=['post'], url_path='images')
    def add_image(self, request, uuid=None):
        event = self.get_object()
        upload = request.FILES.get('image')
        if upload is None:
            raise ValidationError({'image': 'No file was submitted.'})
        if event.images.count() >= MAX_IMAGES_PER_EVENT:
            raise ValidationError({'image': f'At most {MAX_IMAGES_PER_EVENT} images per event.'})
        try:
            extension = validate_image(upload)
        except DjangoValidationError as exc:
            raise ValidationError({'image': exc.messages})
        upload.name = random_name(extension)
        last = event.images.order_by('-position').first()
        image = EventImage(event=event, size=upload.size, position=(last.position + 1) if last else 0)
        image.image.save(upload.name, upload, save=False)
        image.thumbnail.save(random_name('.jpg'), make_thumbnail(upload), save=False)
        image.save()
        return Response(EventImageSerializer(image).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['delete'], url_path=r'images/(?P<image_uuid>[0-9a-f-]+)')
    def delete_image(self, request, uuid=None, image_uuid=None):
        event = self.get_object()
        image = event.images.filter(uuid=image_uuid).first()
        if image is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        image.image.delete(save=False)
        if image.thumbnail:
            image.thumbnail.delete(save=False)
        image.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'], url_path='images/reorder')
    def reorder_images(self, request, uuid=None):
        event = self.get_object()
        order = request.data.get('order', [])
        images = {str(i.uuid): i for i in event.images.all()}
        if not isinstance(order, list) or set(order) != set(images):
            raise ValidationError({'order': 'Provide every image id exactly once.'})
        for position, image_id in enumerate(order):
            EventImage.objects.filter(pk=images[image_id].pk).update(position=position)
        event = self.get_queryset().get(pk=event.pk)
        return Response(EventSerializer(event, context={'request': request}).data)


class TagViewSet(viewsets.ModelViewSet):
    serializer_class = TagSerializer
    lookup_field = 'uuid'
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']
    pagination_class = None

    def get_queryset(self):
        return (Tag.objects.filter(user=self.request.user)
                .annotate(event_count=Count('events', filter=Q(events__deleted_at__isnull=True), distinct=True)))


@extend_schema(responses=OpenApiTypes.OBJECT)
@api_view(['GET'])
def dashboard(request):
    user = request.user
    live_entities = Entity.objects.filter(user=user, deleted_at__isnull=True)
    live_events = Event.objects.filter(entity__in=live_entities, deleted_at__isnull=True)

    since = (timezone.now().date().replace(day=1) - datetime.timedelta(days=330)).replace(day=1)
    monthly = {row['month'].strftime('%Y-%m'): row['n'] for row in
               live_events.filter(EventDate__gte=since).annotate(month=TruncMonth('EventDate'))
               .values('month').annotate(n=Count('id'))}
    months, cursor = [], timezone.now().date().replace(day=1)
    for _ in range(12):
        months.append(cursor.strftime('%Y-%m'))
        cursor = (cursor - datetime.timedelta(days=1)).replace(day=1)
    months.reverse()

    recent = live_events.order_by('-created_at', '-id')[:8]
    top = live_entities.annotate(n=Count('events', filter=Q(events__deleted_at__isnull=True))).order_by('-n')[:5]
    return Response({
        'counts': {'entities': live_entities.count(), 'events': live_events.count(),
                   'tags': Tag.objects.filter(user=user).count(),
                   'images': EventImage.objects.filter(event__in=live_events).count()},
        'recent_events': EventSerializer(recent, many=True, context={'request': request}).data,
        'per_month': [{'month': m, 'count': monthly.get(m, 0)} for m in months],
        'top_entities': [{'id': str(e.uuid), 'name': e.EntityName, 'event_count': e.n} for e in top],
    })
