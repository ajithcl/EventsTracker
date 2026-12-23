import datetime

from django.core.exceptions import ValidationError as DjangoValidationError
from django.conf import settings
from rest_framework import serializers

from django.core.files.storage import default_storage

from common.images import random_name, validate_image
from .models import Entity


class EntitySerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(source='uuid', read_only=True)
    name = serializers.CharField(source='EntityName', max_length=20)
    comments = serializers.CharField(source='Comments', max_length=1000, required=False, allow_blank=True)
    created = serializers.DateField(source='CreatedDate', read_only=True)
    updated = serializers.DateField(source='UpdatedDate', read_only=True)
    cover = serializers.SerializerMethodField()
    cover_file = serializers.ImageField(write_only=True, required=False, allow_null=True)
    remove_cover = serializers.BooleanField(write_only=True, required=False, default=False)
    event_count = serializers.IntegerField(read_only=True, default=0)
    last_event_date = serializers.DateField(read_only=True, default=None)

    class Meta:
        model = Entity
        fields = ['id', 'name', 'comments', 'category', 'created', 'updated', 'deleted_at', 'cover',
                  'cover_file', 'remove_cover', 'event_count', 'last_event_date']
        read_only_fields = ['deleted_at']

    def get_cover(self, entity) -> str | None:
        return f'{settings.MEDIA_URL}entities/{entity.ImageFileName}' if entity.ImageFileName else None

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('This field may not be blank.')
        return value

    def _apply_cover(self, validated_data, instance=None):
        cover_file = validated_data.pop('cover_file', None)
        remove = validated_data.pop('remove_cover', False)
        if cover_file is not None:
            try:
                extension = validate_image(cover_file)
            except DjangoValidationError as exc:
                raise serializers.ValidationError({'cover_file': exc.messages})
            stored = default_storage.save(f'entities/entity_{random_name(extension)}', cover_file)
            validated_data['ImageFileName'] = stored.rsplit('/', 1)[-1]
        elif remove:
            validated_data['ImageFileName'] = ''

    def create(self, validated_data):
        self._apply_cover(validated_data)
        today = datetime.date.today()
        return Entity.objects.create(user=self.context['request'].user, CreatedDate=today,
                                     UpdatedDate=today, **validated_data)

    def update(self, instance, validated_data):
        self._apply_cover(validated_data, instance)
        validated_data['UpdatedDate'] = datetime.date.today()
        return super().update(instance, validated_data)
