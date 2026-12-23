import datetime

from django.conf import settings
from rest_framework import serializers

from entities.models import Entity
from .models import Event, EventImage, Tag


class TagSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(source='uuid', read_only=True)
    event_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Tag
        fields = ['id', 'name', 'color', 'event_count']

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('This field may not be blank.')
        user = self.context['request'].user
        clash = Tag.objects.filter(user=user, name__iexact=value)
        if self.instance:
            clash = clash.exclude(pk=self.instance.pk)
        if clash.exists():
            raise serializers.ValidationError('You already have a tag with this name.')
        return value

    def validate_color(self, value):
        if len(value) != 7 or not value.startswith('#') or any(c not in '0123456789abcdefABCDEF' for c in value[1:]):
            raise serializers.ValidationError('Use a colour like #6366f1.')
        return value

    def create(self, validated_data):
        return Tag.objects.create(user=self.context['request'].user, **validated_data)


class TagBriefSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(source='uuid', read_only=True)

    class Meta:
        model = Tag
        fields = ['id', 'name', 'color']


class EventImageSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(source='uuid', read_only=True)
    url = serializers.SerializerMethodField()
    thumbnail_url = serializers.SerializerMethodField()

    class Meta:
        model = EventImage
        fields = ['id', 'url', 'thumbnail_url', 'size', 'position']

    def get_url(self, image) -> str | None:
        return f'{settings.MEDIA_URL}{image.image.name}'

    def get_thumbnail_url(self, image) -> str | None:
        # Falls back to the original until a thumbnail has been generated.
        return f'{settings.MEDIA_URL}{(image.thumbnail.name or image.image.name)}'


class EventSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(source='uuid', read_only=True)
    entity = serializers.UUIDField(write_only=True, required=False)
    entity_id = serializers.UUIDField(source='entity.uuid', read_only=True)
    entity_name = serializers.CharField(source='entity.EntityName', read_only=True)
    name = serializers.CharField(source='EventName', max_length=25)
    date = serializers.DateField(source='EventDate', required=False)
    comments = serializers.CharField(source='Comments', max_length=500, required=False, allow_blank=True)
    tags = serializers.ListField(child=serializers.CharField(max_length=30), write_only=True, required=False)
    tag_list = TagBriefSerializer(source='tags', many=True, read_only=True)
    images = EventImageSerializer(many=True, read_only=True)

    class Meta:
        model = Event
        fields = ['id', 'entity', 'entity_id', 'entity_name', 'name', 'date', 'comments', 'tags', 'tag_list',
                  'images', 'created_at', 'deleted_at']
        read_only_fields = ['created_at', 'deleted_at']

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('This field may not be blank.')
        return value

    def validate_tags(self, names):
        cleaned = []
        for name in names:
            name = name.strip()
            if name and name.lower() not in [c.lower() for c in cleaned]:
                cleaned.append(name)
        if len(cleaned) > 10:
            raise serializers.ValidationError('At most 10 tags per event.')
        return cleaned

    def validate(self, attrs):
        user = self.context['request'].user
        entity_uuid = attrs.pop('entity', None)
        if entity_uuid is not None:
            entity = Entity.objects.filter(uuid=entity_uuid, user=user, deleted_at__isnull=True).first()
            if entity is None:
                raise serializers.ValidationError({'entity': 'Entity not found.'})
            attrs['entity'] = entity
        elif self.instance is None:
            raise serializers.ValidationError({'entity': 'This field is required.'})
        return attrs

    def _set_tags(self, event, names):
        user = self.context['request'].user
        tags = []
        for name in names:
            tag = Tag.objects.filter(user=user, name__iexact=name).first() or Tag.objects.create(user=user, name=name)
            tags.append(tag)
        event.tags.set(tags)

    def create(self, validated_data):
        names = validated_data.pop('tags', [])
        validated_data.setdefault('EventDate', datetime.date.today())
        event = Event.objects.create(**validated_data)
        self._set_tags(event, names)
        return event

    def update(self, instance, validated_data):
        names = validated_data.pop('tags', None)
        event = super().update(instance, validated_data)
        if names is not None:
            self._set_tags(event, names)
        return event
