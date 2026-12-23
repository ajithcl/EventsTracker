import datetime

from django.core.management.base import BaseCommand
from django.utils import timezone

from entities.models import Entity
from events.models import Event


class Command(BaseCommand):
    help = 'Permanently delete entities and events that have been in the trash for more than N days.'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=30)

    def handle(self, *args, **options):
        cutoff = timezone.now() - datetime.timedelta(days=options['days'])
        events, _ = Event.objects.filter(deleted_at__lt=cutoff).delete()
        entities, _ = Entity.objects.filter(deleted_at__lt=cutoff).delete()
        self.stdout.write(f'Purged rows: events side {events}, entities side {entities}')
