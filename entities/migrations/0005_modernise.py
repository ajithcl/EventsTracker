import uuid

from django.db import migrations, models


def fill_uuids(apps, schema_editor):
    Entity = apps.get_model('entities', 'Entity')
    for entity in Entity.objects.all():
        entity.uuid = uuid.uuid4()
        entity.save(update_fields=['uuid'])


class Migration(migrations.Migration):

    dependencies = [('entities', '0004_entity_user')]

    operations = [
        migrations.AddField('entity', 'category', models.CharField(blank=True, max_length=30)),
        migrations.AddField('entity', 'deleted_at',
                            models.DateTimeField(blank=True, db_index=True, null=True)),
        migrations.AddField('entity', 'uuid', models.UUIDField(null=True, editable=False)),
        migrations.RunPython(fill_uuids, migrations.RunPython.noop),
        migrations.AlterField('entity', 'uuid',
                              models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
    ]
