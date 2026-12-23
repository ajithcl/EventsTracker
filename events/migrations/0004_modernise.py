import os
import uuid

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def fill_uuids(apps, schema_editor):
    Event = apps.get_model('events', 'Event')
    for event in Event.objects.all():
        event.uuid = uuid.uuid4()
        event.save(update_fields=['uuid'])


def copy_legacy_images(apps, schema_editor):
    """Turn each Event.ImageFileName into an EventImage row."""
    Event = apps.get_model('events', 'Event')
    EventImage = apps.get_model('events', 'EventImage')
    media_root = settings.MEDIA_ROOT
    for event in Event.objects.exclude(ImageFileName=''):
        path = os.path.join(media_root, 'events', event.ImageFileName)
        size = os.path.getsize(path) if os.path.exists(path) else 0
        EventImage.objects.create(event=event, image=f'events/{event.ImageFileName}', size=size, position=0)


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('entities', '0005_modernise'),
        ('events', '0003_event_entity'),
    ]

    operations = [
        migrations.CreateModel(
            name='Tag',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('uuid', models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ('name', models.CharField(max_length=30)),
                ('color', models.CharField(default='#6366f1', max_length=7)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                           related_name='tags', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['name']},
        ),
        migrations.AddConstraint('tag', models.UniqueConstraint(fields=('user', 'name'), name='unique_tag_per_user')),
        migrations.AddField('event', 'created_at', models.DateTimeField(auto_now_add=True, null=True)),
        migrations.AddField('event', 'deleted_at', models.DateTimeField(blank=True, db_index=True, null=True)),
        migrations.AddField('event', 'tags', models.ManyToManyField(blank=True, related_name='events', to='events.tag')),
        migrations.AddField('event', 'uuid', models.UUIDField(null=True, editable=False)),
        migrations.RunPython(fill_uuids, migrations.RunPython.noop),
        migrations.AlterField('event', 'uuid', models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
        migrations.CreateModel(
            name='EventImage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('uuid', models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ('image', models.ImageField(max_length=200, upload_to='events/')),
                ('thumbnail', models.ImageField(blank=True, max_length=200, upload_to='events/thumbs/')),
                ('size', models.PositiveIntegerField(default=0)),
                ('position', models.PositiveIntegerField(default=0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('event', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                            related_name='images', to='events.event')),
            ],
            options={'ordering': ['position', 'id']},
        ),
        migrations.RunPython(copy_legacy_images, migrations.RunPython.noop),
    ]
