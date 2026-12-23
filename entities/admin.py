from django.contrib import admin

from .models import Entity


@admin.register(Entity)
class EntityAdmin(admin.ModelAdmin):
    list_display = ('EntityName', 'user', 'category', 'deleted_at')
    list_filter = ('deleted_at', 'category')
    search_fields = ('EntityName',)
