import pytest

pytestmark = pytest.mark.django_db
URL = '/api/v1/entities/'


def create(client, name='Ishaani', **extra):
    return client.post(URL, {'name': name, **extra}, format='json')


def test_requires_login(client):
    assert client.get(URL).status_code in (401, 403)


def test_create_list_and_fields(auth_client):
    r = create(auth_client, comments='daughter', category='Family')
    assert r.status_code == 201, r.content
    body = r.json()
    assert body['name'] == 'Ishaani' and body['category'] == 'Family' and body['cover'] is None
    listing = auth_client.get(URL).json()
    assert listing['count'] == 1 and listing['results'][0]['id'] == body['id']


def test_validation(auth_client):
    assert create(auth_client, name='x' * 21).status_code == 400
    assert create(auth_client, name='   ').status_code == 400


def test_create_requires_csrf(client, user):
    client.force_authenticate(user)  # authenticated but no CSRF header
    from rest_framework.test import APIClient
    api = APIClient(enforce_csrf_checks=True)
    api.login(username='alice', password='Sup3r-secret-pw')
    assert api.post(URL, {'name': 'x'}, format='json').status_code == 403


def test_isolation_between_users(auth_client, other_client):
    entity_id = create(auth_client).json()['id']
    assert other_client.get(URL).json()['count'] == 0
    assert other_client.get(f'{URL}{entity_id}/').status_code == 404
    assert other_client.patch(f'{URL}{entity_id}/', {'name': 'hack'}, format='json').status_code == 404
    assert other_client.delete(f'{URL}{entity_id}/').status_code == 404


def test_search_filter_sort(auth_client):
    create(auth_client, 'Zed', category='Pets')
    create(auth_client, 'Alpha', comments='my car', category='Things')
    names = lambda qs: [e['name'] for e in auth_client.get(URL + qs).json()['results']]
    assert names('') == ['Alpha', 'Zed']
    assert names('?ordering=-name') == ['Zed', 'Alpha']
    assert names('?search=car') == ['Alpha']
    assert names('?category=pets') == ['Zed']
    assert auth_client.get(URL + 'categories/').json() == ['Pets', 'Things']


def test_update(auth_client):
    entity_id = create(auth_client).json()['id']
    r = auth_client.patch(f'{URL}{entity_id}/', {'name': 'Renamed'}, format='json')
    assert r.status_code == 200 and r.json()['name'] == 'Renamed'


def test_cover_upload_and_remove(auth_client, png, settings):
    r = auth_client.post(URL, {'name': 'Pic', 'cover_file': png()}, format='multipart')
    assert r.status_code == 201, r.content
    cover = r.json()['cover']
    assert cover.startswith('/media/entities/entity_') and cover.endswith('.png')
    entity_id = r.json()['id']
    r = auth_client.patch(f'{URL}{entity_id}/', {'remove_cover': True}, format='json')
    assert r.json()['cover'] is None


def test_cover_rejects_bad_file(auth_client):
    from django.core.files.uploadedfile import SimpleUploadedFile
    bad = SimpleUploadedFile('x.png', b'not an image', content_type='image/png')
    assert auth_client.post(URL, {'name': 'Bad', 'cover_file': bad}, format='multipart').status_code == 400


def test_soft_delete_restore_and_purge(auth_client):
    entity_id = create(auth_client).json()['id']
    assert auth_client.delete(f'{URL}{entity_id}/').status_code == 204
    assert auth_client.get(URL).json()['count'] == 0
    assert auth_client.get(f'{URL}{entity_id}/').status_code == 404
    assert auth_client.get(URL + '?trash=1').json()['count'] == 1
    restored = auth_client.post(f'{URL}{entity_id}/restore/')
    assert restored.status_code == 200 and restored.json()['deleted_at'] is None
    assert auth_client.get(URL).json()['count'] == 1
    auth_client.delete(f'{URL}{entity_id}/')
    assert auth_client.delete(f'{URL}{entity_id}/').status_code == 204  # permanent
    assert auth_client.get(URL + '?trash=1').json()['count'] == 0


def test_event_count_and_nested_events(auth_client):
    entity_id = create(auth_client).json()['id']
    for n in range(3):
        auth_client.post('/api/v1/events/', {'entity': entity_id, 'name': f'e{n}', 'date': '2024-01-0%d' % (n + 1)},
                         format='json')
    entity = auth_client.get(f'{URL}{entity_id}/').json()
    assert entity['event_count'] == 3 and entity['last_event_date'] == '2024-01-03'
    events = auth_client.get(f'{URL}{entity_id}/events/').json()
    assert [e['name'] for e in events['results']] == ['e2', 'e1', 'e0']
