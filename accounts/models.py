from django.conf import settings
from django.db import models


class Profile(models.Model):
    THEMES = [('system', 'System'), ('light', 'Light'), ('dark', 'Dark')]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    display_name = models.CharField(max_length=60, blank=True)
    theme = models.CharField(max_length=10, choices=THEMES, default='system')

    def __str__(self):
        return self.display_name or self.user.get_username()


def get_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile
