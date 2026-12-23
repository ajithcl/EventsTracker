import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def link_entities(apps, schema_editor):
    Event = apps.get_model('events', 'Event')
    Entity = apps.get_model('entities', 'Entity')
    User = apps.get_model(*settings.AUTH_USER_MODEL.split('.'))
    users = {u.username: u for u in User.objects.all()}
    fallback = User.objects.filter(is_superuser=True).first() or User.objects.first()
    today = __import__('datetime').date.today()

    for event in Event.objects.all():
        user = users.get(event.UserId, fallback)
        wanted = (event.EntityName or '').strip().lower()
        entity = next((e for e in Entity.objects.filter(user=user).order_by('id')
                       if e.EntityName.strip().lower() == wanted), None)
        if entity is None:
            # Event pointed at a name with no matching entity: keep the data
            # by recreating that entity.
            entity = Entity.objects.create(user=user, EntityName=(event.EntityName or 'Unknown')[:20],
                                           CreatedDate=today, UpdatedDate=today,
                                           Comments='Recovered during migration', ImageFileName='')
        event.entity = entity
        event.save(update_fields=['entity'])


class Migration(migrations.Migration):

    dependencies = [
        ('entities', '0004_entity_user'),
        ('events', '0002_auto_20211020_1945'),
    ]

    operations = [
        migrations.AddField(
            model_name='event',
            name='entity',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE,
                                    related_name='events', to='entities.entity'),
        ),
        migrations.RunPython(link_entities, migrations.RunPython.noop),
        migrations.RemoveField(model_name='event', name='EntityName'),
        migrations.RemoveField(model_name='event', name='UserId'),
        migrations.AlterField(
            model_name='event',
            name='entity',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                    related_name='events', to='entities.entity'),
        ),
        migrations.AlterField(
            model_name='event',
            name='Comments',
            field=models.CharField(blank=True, max_length=500),
        ),
        migrations.AlterField(
            model_name='event',
            name='ImageFileName',
            field=models.CharField(blank=True, default='', max_length=50),
        ),
    ]
