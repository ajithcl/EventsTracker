import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings

from entities.models import Entity
from events.models import Event

MEDIA = tempfile.mkdtemp()
PNG = b'\x89PNG\r\n\x1a\n' + b'0' * 20


@override_settings(MEDIA_ROOT=MEDIA)
class SecurityTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        self.alice = User.objects.create_user('alice', password='pw-alice-1')
        self.bob = User.objects.create_user('bob', password='pw-bob-1')
        self.alice_entity = Entity.objects.create(user=self.alice, EntityName='A', CreatedDate='2024-01-01',
                                                  UpdatedDate='2024-01-01')
        self.client = Client(enforce_csrf_checks=True)

    def login(self, client=None, name='alice', pw='pw-alice-1'):
        client = client or self.client
        client.get('/')
        token = client.cookies['csrftoken'].value
        return client.post('/login/verify_login', {'login_name': name, 'login_password': pw,
                                                   'csrfmiddlewaretoken': token})

    def token(self):
        self.client.get('/')
        return self.client.cookies['csrftoken'].value

    def test_pages_and_apis_require_login(self):
        for url in ('/entities/', '/events/?entity=1'):
            self.assertEqual(self.client.get(url).status_code, 302)
        for url in ('/entities/get_entities', '/events/get_events?entity_id=1'):
            self.assertEqual(self.client.get(url).status_code, 401)

    def test_login_is_post_only_and_csrf_protected(self):
        self.assertEqual(self.client.get('/login/verify_login').status_code, 405)
        self.assertEqual(self.client.post('/login/verify_login', {'login_name': 'alice',
                                                                  'login_password': 'pw-alice-1'}).status_code, 403)
        self.assertEqual(self.login().json()['result'], 'success')
        self.assertEqual(self.client.get('/entities/').status_code, 200)

    def test_bad_password_rejected(self):
        self.assertEqual(self.login(pw='wrong').json()['result'], 'error')

    def test_create_requires_csrf_token(self):
        self.login()
        r = self.client.post('/entities/create_entity', {'entity_name': 'X'})
        self.assertEqual(r.status_code, 403)

    def test_create_entity_and_isolation(self):
        self.login()
        r = self.client.post('/entities/create_entity', {'entity_name': '<b>x</b>', 'comments': 'c',
                                                         'csrfmiddlewaretoken': self.token()})
        self.assertEqual(r.json()['result'], 'success', r.json())
        names = [e['name'] for e in self.client.get('/entities/get_entities').json()['data']]
        self.assertIn('<b>x</b>', names)

        bob = Client()
        self.login(bob, 'bob', 'pw-bob-1')
        self.assertEqual(bob.get('/entities/get_entities').json()['data'], [])

    def test_cannot_use_another_users_entity(self):
        bob = Client(enforce_csrf_checks=True)
        self.login(bob, 'bob', 'pw-bob-1')
        token = bob.cookies['csrftoken'].value
        r = bob.post('/events/create_event', {'entity_id': self.alice_entity.id, 'event_name': 'e',
                                              'csrfmiddlewaretoken': token})
        self.assertEqual(r.json()['result'], 'error')
        self.assertEqual(Event.objects.count(), 0)
        self.assertEqual(bob.get(f'/events/get_events?entity_id={self.alice_entity.id}').json()['result'], 'error')
        self.assertEqual(bob.get(f'/events/?entity={self.alice_entity.id}').status_code, 404)

    def test_create_event_with_valid_image(self):
        self.login()
        r = self.client.post('/events/create_event', {
            'entity_id': self.alice_entity.id, 'event_name': 'e', 'comments': 'c',
            'image_path': SimpleUploadedFile('p.png', PNG), 'csrfmiddlewaretoken': self.token()})
        self.assertEqual(r.json()['result'], 'success', r.json())
        event = Event.objects.get()
        self.assertTrue(event.ImageFileName.startswith('event_') and event.ImageFileName.endswith('.png'))

    def test_rejects_bad_uploads(self):
        self.login()
        for name, content in (('x.html', b'<script>'), ('x.png', b'not a png'), ('noext', PNG)):
            r = self.client.post('/events/create_event', {
                'entity_id': self.alice_entity.id, 'event_name': 'e',
                'image_path': SimpleUploadedFile(name, content), 'csrfmiddlewaretoken': self.token()})
            self.assertEqual(r.json()['result'], 'error', name)
        self.assertEqual(Event.objects.count(), 0)

    def test_field_length_validated(self):
        self.login()
        r = self.client.post('/events/create_event', {'entity_id': self.alice_entity.id, 'event_name': 'x' * 30,
                                                      'csrfmiddlewaretoken': self.token()})
        self.assertEqual(r.json()['result'], 'error')

    def test_logout(self):
        self.login()
        self.client.get('/logout')
        self.assertEqual(self.client.get('/entities/').status_code, 302)
