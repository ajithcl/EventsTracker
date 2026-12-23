from django.db import models

from entities.models import Entity


class Event(models.Model):
    entity = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name='events')
    EventDate = models.DateField()
    EventName = models.CharField(max_length=25)
    Comments = models.CharField(max_length=500, blank=True)
    ImageFileName = models.CharField(max_length=50, blank=True, default='')

    def __str__(self):
        return self.EventName
