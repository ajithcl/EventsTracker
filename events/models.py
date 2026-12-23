import uuid

from django.conf import settings
from django.db import models

from entities.models import Entity


class Tag(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tags')
    name = models.CharField(max_length=30)
    color = models.CharField(max_length=7, default='#6366f1')

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'name'], name='unique_tag_per_user')]
        ordering = ['name']

    def __str__(self):
        return self.name


class Event(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    entity = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name='events')
    EventDate = models.DateField()
    EventName = models.CharField(max_length=25)
    Comments = models.CharField(max_length=500, blank=True)
    ImageFileName = models.CharField(max_length=50, blank=True, default='')  # legacy, see EventImage
    tags = models.ManyToManyField(Tag, related_name='events', blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    deleted_at = models.DateTimeField(null=True, blank=True, db_index=True)

    def __str__(self):
        return self.EventName


class EventImage(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='events/', max_length=200)
    thumbnail = models.ImageField(upload_to='events/thumbs/', max_length=200, blank=True)
    size = models.PositiveIntegerField(default=0)
    position = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['position', 'id']
