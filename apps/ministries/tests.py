from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase
from rest_framework.test import APIClient, APITestCase

from apps.accounts.models import User

from .models import Ministry

URL = '/api/v1/ministries/'


class MinistryApiTests(APITestCase):
    def setUp(self):
        admin = User.objects.create_superuser(email='admin@example.com', password='x-Test-12345')
        self.client.force_authenticate(admin)
        self.music = Ministry.objects.get(slug='music')

    def test_seed(self):
        self.assertEqual(Ministry.objects.filter(is_permanent=True, parent=None).count(), 15)
        self.assertEqual(Ministry.objects.filter(is_permanent=True, parent__isnull=False).count(), 5)

    def test_permanent_is_editable_but_protected(self):
        url = f'{URL}{self.music.pk}/'
        ok = self.client.patch(url, {'meeting_day': 'Friday', 'name': 'Music'}, format='multipart')
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(self.client.patch(url, {'name': 'Other'}).status_code, 400)
        self.assertEqual(self.client.delete(url).status_code, 400)

    def test_sub_ministries(self):
        self.assertEqual(self.client.post(URL, {'name': 'New main'}).status_code, 400)
        made = self.client.post(URL, {'name': 'Choir', 'parent': self.music.pk})
        self.assertEqual(made.status_code, 201)
        self.assertEqual(self.client.delete(f"{URL}{made.data['id']}/").status_code, 204)

    def test_public_cannot_write(self):
        public = APIClient()
        self.assertEqual(public.get(f'{URL}top_level/').status_code, 200)
        self.assertIn(public.patch(f'{URL}{self.music.pk}/', {'location': 'x'}).status_code, (401, 403))


class SeedKeepsExistingDataTests(TransactionTestCase):
    def test_existing_record_is_reused(self):
        executor = MigrationExecutor(connection)
        executor.migrate([('ministries', '0003_ministry_details_and_permanence')])
        old = executor.loader.project_state(
            [('ministries', '0003_ministry_details_and_permanence')]).apps.get_model('ministries', 'Ministry')
        old.objects.all().delete()
        saved = old.objects.create(name='Youth', description='Our own text')

        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
        youth = Ministry.objects.get(slug='adventist-youth-ministries')
        self.assertEqual((youth.pk, youth.description), (saved.pk, 'Our own text'))
