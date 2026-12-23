import pytest
from django.core.cache import cache
from rest_framework.test import APIClient


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()  # resets throttle counters between tests
    yield


@pytest.fixture
def user(django_user_model):
    return django_user_model.objects.create_user('alice', password='Sup3r-secret-pw')


@pytest.fixture
def other_user(django_user_model):
    return django_user_model.objects.create_user('bob', password='Sup3r-secret-pw')


@pytest.fixture
def client():
    return APIClient(enforce_csrf_checks=True)


def _csrf_login(api, username, password='Sup3r-secret-pw'):
    api.get('/api/v1/auth/csrf')
    token = api.cookies['csrftoken'].value
    api.defaults['HTTP_X_CSRFTOKEN'] = token
    response = api.post('/api/v1/auth/login', {'username': username, 'password': password}, format='json')
    assert response.status_code == 200, response.content
    api.defaults['HTTP_X_CSRFTOKEN'] = api.cookies['csrftoken'].value
    return api


@pytest.fixture
def auth_client(user):
    return _csrf_login(APIClient(enforce_csrf_checks=True), 'alice')


@pytest.fixture
def other_client(other_user):
    return _csrf_login(APIClient(enforce_csrf_checks=True), 'bob')


@pytest.fixture(autouse=True)
def _tmp_media(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / 'media'


def make_png(name='p.png', size=(40, 30), color=(200, 40, 40)):
    import io
    from django.core.files.uploadedfile import SimpleUploadedFile
    from PIL import Image
    buffer = io.BytesIO()
    Image.new('RGB', size, color).save(buffer, format='PNG')
    return SimpleUploadedFile(name, buffer.getvalue(), content_type='image/png')


@pytest.fixture
def png():
    return make_png
