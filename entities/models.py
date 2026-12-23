import uuid

from django.conf import settings
from django.db import models


class Entity(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='entities')
    EntityName = models.CharField(max_length=20)
    CreatedDate = models.DateField()
    UpdatedDate = models.DateField()
    Comments = models.CharField(max_length=1000, blank=True)
    ImageFileName = models.CharField(max_length=50, blank=True)
    category = models.CharField(max_length=30, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True, db_index=True)

    def __str__(self):
        return self.EntityName
