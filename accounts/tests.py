import pytest
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def csrf(api):
    api.get('/api/v1/auth/csrf')
    api.defaults['HTTP_X_CSRFTOKEN'] = api.cookies['csrftoken'].value
    return api


def test_me_requires_login(client):
    assert client.get('/api/v1/auth/me').status_code in (401, 403)


def test_login_needs_csrf(client, user):
    r = client.post('/api/v1/auth/login', {'username': 'alice', 'password': 'Sup3r-secret-pw'}, format='json')
    assert r.status_code == 403


def test_login_success_and_me(client, user):
    csrf(client)
    r = client.post('/api/v1/auth/login', {'username': 'alice', 'password': 'Sup3r-secret-pw'}, format='json')
    assert r.status_code == 200
    assert r.json()['username'] == 'alice'
    assert client.get('/api/v1/auth/me').json()['theme'] == 'system'


def test_login_bad_password(client, user):
    csrf(client)
    r = client.post('/api/v1/auth/login', {'username': 'alice', 'password': 'nope'}, format='json')
    assert r.status_code == 400


def test_login_is_rate_limited(client, user):
    csrf(client)
    codes = [client.post('/api/v1/auth/login', {'username': 'alice', 'password': 'x'}, format='json').status_code
             for _ in range(25)]
    assert 429 in codes


def test_register_creates_and_logs_in(client):
    csrf(client)
    r = client.post('/api/v1/auth/register',
                    {'username': 'carol', 'password': 'Another-str0ng-pw'}, format='json')
    assert r.status_code == 201
    assert client.get('/api/v1/auth/me').json()['username'] == 'carol'


def test_register_rejects_weak_password_and_duplicates(client, user):
    csrf(client)
    assert client.post('/api/v1/auth/register', {'username': 'dave', 'password': '12345678'},
                       format='json').status_code == 400
    assert client.post('/api/v1/auth/register', {'username': 'ALICE', 'password': 'Another-str0ng-pw'},
                       format='json').status_code == 400


def test_register_can_be_closed(client, settings):
    settings.REGISTRATION_OPEN = False
    csrf(client)
    r = client.post('/api/v1/auth/register', {'username': 'eve', 'password': 'Another-str0ng-pw'}, format='json')
    assert r.status_code == 403
    assert client.get('/api/v1/auth/config').json() == {'registration_open': False}


def test_update_profile_and_password(auth_client):
    r = auth_client.patch('/api/v1/auth/me', {'display_name': 'Ali', 'theme': 'dark'}, format='json')
    assert r.json()['display_name'] == 'Ali' and r.json()['theme'] == 'dark'
    assert auth_client.patch('/api/v1/auth/me', {'theme': 'neon'}, format='json').status_code == 400

    bad = auth_client.post('/api/v1/auth/password',
                           {'current_password': 'wrong', 'new_password': 'Brand-new-pw-77'}, format='json')
    assert bad.status_code == 400
    ok = auth_client.post('/api/v1/auth/password',
                          {'current_password': 'Sup3r-secret-pw', 'new_password': 'Brand-new-pw-77'}, format='json')
    assert ok.status_code == 204
    assert auth_client.get('/api/v1/auth/me').status_code == 200  # session survives


def test_logout(auth_client):
    assert auth_client.post('/api/v1/auth/logout').status_code == 204
    assert auth_client.get('/api/v1/auth/me').status_code in (401, 403)
