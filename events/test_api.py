import pytest

pytestmark = pytest.mark.django_db
EVENTS = '/api/v1/events/'


@pytest.fixture
def entity(auth_client):
    return auth_client.post('/api/v1/entities/', {'name': 'Ishaani'}, format='json').json()


def make_event(client, entity, name='Birthday', **extra):
    return client.post(EVENTS, {'entity': entity['id'], 'name': name, **extra}, format='json')


def test_create_event_with_tags(auth_client, entity):
    r = make_event(auth_client, entity, date='2024-05-01', comments='cake', tags=['Family', 'family', 'Party'])
    assert r.status_code == 201, r.content
    body = r.json()
    assert body['entity_name'] == 'Ishaani' and body['date'] == '2024-05-01'
    assert sorted(t['name'] for t in body['tag_list']) == ['Family', 'Party']
    assert auth_client.get('/api/v1/tags/').json()[0]['event_count'] == 1


def test_defaults_and_validation(auth_client, entity):
    assert make_event(auth_client, entity).json()['date']  # defaults to today
    assert make_event(auth_client, entity, name='x' * 26).status_code == 400
    assert make_event(auth_client, entity, name='  ').status_code == 400
    assert auth_client.post(EVENTS, {'name': 'no entity'}, format='json').status_code == 400
    assert make_event(auth_client, entity, tags=[f't{i}' for i in range(11)]).status_code == 400


def test_cannot_use_other_users_entity(auth_client, other_client, entity):
    r = make_event(other_client, entity)
    assert r.status_code == 400
    event_id = make_event(auth_client, entity).json()['id']
    assert other_client.get(f'{EVENTS}{event_id}/').status_code == 404
    assert other_client.delete(f'{EVENTS}{event_id}/').status_code == 404
    assert other_client.get(EVENTS).json()['count'] == 0


def test_filters_and_sorting(auth_client, entity):
    make_event(auth_client, entity, 'Old', date='2020-01-01', tags=['a'])
    make_event(auth_client, entity, 'Mid', date='2022-06-01', comments='fun trip', tags=['b'])
    make_event(auth_client, entity, 'New', date='2024-01-01', tags=['a', 'b'])
    names = lambda qs: [e['name'] for e in auth_client.get(EVENTS + qs).json()['results']]
    assert names('') == ['New', 'Mid', 'Old']
    assert names('?ordering=date') == ['Old', 'Mid', 'New']
    assert names('?date_from=2021-01-01&date_to=2023-01-01') == ['Mid']
    assert names('?tag=a') == ['New', 'Old']
    assert names('?search=trip') == ['Mid']
    assert names(f'?entity={entity["id"]}') == ['New', 'Mid', 'Old']
    assert auth_client.get(EVENTS + '?date_from=bad').status_code == 400
    assert auth_client.get(EVENTS + '?entity=not-a-uuid').status_code == 400


def test_update_replaces_tags(auth_client, entity):
    event = make_event(auth_client, entity, tags=['a', 'b']).json()
    r = auth_client.patch(f'{EVENTS}{event["id"]}/', {'name': 'Renamed', 'tags': ['c']}, format='json')
    assert r.json()['name'] == 'Renamed' and [t['name'] for t in r.json()['tag_list']] == ['c']


def test_trash_restore_purge(auth_client, entity):
    event_id = make_event(auth_client, entity).json()['id']
    auth_client.delete(f'{EVENTS}{event_id}/')
    assert auth_client.get(EVENTS).json()['count'] == 0
    assert auth_client.get(EVENTS + '?trash=1').json()['count'] == 1
    assert auth_client.post(f'{EVENTS}{event_id}/restore/').status_code == 200
    assert auth_client.get(EVENTS).json()['count'] == 1
    auth_client.delete(f'{EVENTS}{event_id}/')
    assert auth_client.delete(f'{EVENTS}{event_id}/').status_code == 204
    assert auth_client.get(EVENTS + '?trash=1').json()['count'] == 0


def test_deleting_entity_hides_its_events(auth_client, entity):
    make_event(auth_client, entity)
    auth_client.delete(f'/api/v1/entities/{entity["id"]}/')
    assert auth_client.get(EVENTS).json()['count'] == 0
    auth_client.post(f'/api/v1/entities/{entity["id"]}/restore/')
    assert auth_client.get(EVENTS).json()['count'] == 1


def test_image_upload_thumbnail_reorder_delete(auth_client, entity, png, settings):
    event_id = make_event(auth_client, entity).json()['id']
    ids = []
    for n in range(2):
        r = auth_client.post(f'{EVENTS}{event_id}/images/', {'image': png(f'p{n}.png')}, format='multipart')
        assert r.status_code == 201, r.content
        body = r.json()
        assert body['url'].startswith('/media/events/') and body['thumbnail_url'].startswith('/media/events/thumbs/')
        assert (settings.MEDIA_ROOT / body['thumbnail_url'].removeprefix('/media/')).exists()
        ids.append(body['id'])
    r = auth_client.post(f'{EVENTS}{event_id}/images/reorder/', {'order': ids[::-1]}, format='json')
    assert [i['id'] for i in r.json()['images']] == ids[::-1]
    assert auth_client.post(f'{EVENTS}{event_id}/images/reorder/', {'order': ids[:1]}, format='json').status_code == 400
    assert auth_client.delete(f'{EVENTS}{event_id}/images/{ids[0]}/').status_code == 204
    assert len(auth_client.get(f'{EVENTS}{event_id}/').json()['images']) == 1


def test_image_rejections(auth_client, other_client, entity, png):
    from django.core.files.uploadedfile import SimpleUploadedFile
    event_id = make_event(auth_client, entity).json()['id']
    url = f'{EVENTS}{event_id}/images/'
    for bad in (SimpleUploadedFile('x.html', b'<script>'), SimpleUploadedFile('x.png', b'nope'),
                SimpleUploadedFile('noext', b'\x89PNG\r\n\x1a\n')):
        assert auth_client.post(url, {'image': bad}, format='multipart').status_code == 400
    assert auth_client.post(url, {}, format='multipart').status_code == 400
    assert other_client.post(url, {'image': png()}, format='multipart').status_code == 404


def test_image_limit(auth_client, entity, png):
    event_id = make_event(auth_client, entity).json()['id']
    for n in range(10):
        assert auth_client.post(f'{EVENTS}{event_id}/images/', {'image': png(f'{n}.png')},
                                format='multipart').status_code == 201
    assert auth_client.post(f'{EVENTS}{event_id}/images/', {'image': png('x.png')},
                            format='multipart').status_code == 400


def test_tags_crud_and_isolation(auth_client, other_client):
    r = auth_client.post('/api/v1/tags/', {'name': 'Trip', 'color': '#ff0000'}, format='json')
    assert r.status_code == 201
    tag_id = r.json()['id']
    assert auth_client.post('/api/v1/tags/', {'name': 'trip'}, format='json').status_code == 400
    assert auth_client.post('/api/v1/tags/', {'name': 'x', 'color': 'red'}, format='json').status_code == 400
    assert other_client.get('/api/v1/tags/').json() == []
    assert other_client.delete(f'/api/v1/tags/{tag_id}/').status_code == 404
    assert auth_client.patch(f'/api/v1/tags/{tag_id}/', {'name': 'Trips'}, format='json').json()['name'] == 'Trips'
    assert auth_client.delete(f'/api/v1/tags/{tag_id}/').status_code == 204


def test_dashboard(auth_client, entity):
    make_event(auth_client, entity, tags=['a'])
    make_event(auth_client, entity, 'Two')
    data = auth_client.get('/api/v1/dashboard/').json()
    assert data['counts'] == {'entities': 1, 'events': 2, 'tags': 1, 'images': 0}
    assert len(data['per_month']) == 12 and sum(m['count'] for m in data['per_month']) == 2
    assert data['top_entities'][0]['event_count'] == 2
    assert len(data['recent_events']) == 2


def test_purge_trash_command(auth_client, entity):
    from django.core.management import call_command
    from django.utils import timezone
    import datetime
    from events.models import Event
    old = make_event(auth_client, entity, 'Old').json()['id']
    fresh = make_event(auth_client, entity, 'Fresh').json()['id']
    for event_id in (old, fresh):
        auth_client.delete(f'{EVENTS}{event_id}/')
    Event.objects.filter(uuid=old).update(deleted_at=timezone.now() - datetime.timedelta(days=40))
    call_command('purge_trash')
    assert list(Event.objects.values_list('uuid', flat=True)) == [__import__('uuid').UUID(fresh)]
