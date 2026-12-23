from django.core.management.base import BaseCommand

from common.images import make_thumbnail
from events.models import EventImage


class Command(BaseCommand):
    help = 'Create thumbnails for event images that do not have one (e.g. migrated legacy images).'

    def handle(self, *args, **options):
        made = missing = 0
        for image in EventImage.objects.filter(thumbnail=''):
            try:
                with image.image.open('rb') as source:
                    image.thumbnail.save('t.jpg', make_thumbnail(source), save=False)
                    image.size = image.size or image.image.size
                image.save()
                made += 1
            except (FileNotFoundError, OSError, ValueError):
                missing += 1
        self.stdout.write(f'Thumbnails created: {made}; unreadable or missing files: {missing}')
