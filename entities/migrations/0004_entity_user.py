import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def link_users(apps, schema_editor):
    Entity = apps.get_model('entities', 'Entity')
    User = apps.get_model(*settings.AUTH_USER_MODEL.split('.'))
    users = {u.username: u for u in User.objects.all()}
    for entity in Entity.objects.all():
        user = users.get(entity.UserId)
        if user is None:
            # Unknown owner: keep the data, hand it to the first superuser/user.
            user = (User.objects.filter(is_superuser=True).first() or User.objects.first())
        entity.user = user
        entity.save(update_fields=['user'])


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('entities', '0003_entity_userid'),
    ]

    operations = [
        migrations.AddField(
            model_name='entity',
            name='user',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE,
                                    related_name='entities', to=settings.AUTH_USER_MODEL),
        ),
        migrations.RunPython(link_users, migrations.RunPython.noop),
        migrations.RemoveField(model_name='entity', name='UserId'),
        migrations.AlterField(
            model_name='entity',
            name='user',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                    related_name='entities', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='entity',
            name='Comments',
            field=models.CharField(blank=True, max_length=1000),
        ),
        migrations.AlterField(
            model_name='entity',
            name='ImageFileName',
            field=models.CharField(blank=True, max_length=50),
        ),
    ]
