from django.contrib import admin

from .models import Event, EventImage, Tag


class EventImageInline(admin.TabularInline):
    model = EventImage
    extra = 0


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('EventName', 'entity', 'EventDate', 'deleted_at')
    list_filter = ('deleted_at',)
    inlines = [EventImageInline]


admin.site.register(Tag)
