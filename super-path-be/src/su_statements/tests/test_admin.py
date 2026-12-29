import json
from base64 import b64decode, b64encode
from datetime import timedelta
from io import StringIO
from secrets import token_urlsafe
from urllib.parse import parse_qs

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import CommandError, call_command
from django.test import override_settings
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework.test import APIClient

from su_statements.constants.statement_fields import SCALAR_FIELDS
from su_statements.models import StatementImport, StatementImportEvent
from sucore.pagination import SuCursorPagination

from .pdfs import CLEAN, make_pdf
from .test_imports import ImportTestCase

ADMIN = '/api/v1/admin/'
PAGE = SuCursorPagination.page_size


class AdminTestCase(ImportTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.admin = self.make_staff('Import administrator')
        self.support = self.make_staff('Import support')

    def make_staff(self, role: str) -> APIClient:
        user = get_user_model().objects.create_user(username=role)
        user.groups.add(Group.objects.get(name=role))
        client = APIClient()
        client.force_authenticate(user)
        return client

    def failed_import(self) -> str:
        uuid: str = self.upload(make_pdf(['Invoice', 'Total $20.00']), 'sarah.pdf').json()['uuid']
        call_command('process_imports', once=True)
        return uuid


class AdminAccessTests(AdminTestCase):
    def test_each_role_reaches_only_its_endpoints(self) -> None:
        uuid = self.failed_import()
        monitoring = [f'{ADMIN}imports/overview/', f'{ADMIN}imports/', f'{ADMIN}imports/{uuid}/']
        audit = [f'{ADMIN}audit-events/']
        for client, monitor_status, audit_status in (
            (APIClient(), 401, 401),
            (self.client, 403, 403),
            (self.support, 200, 403),
            (self.admin, 200, 200),
        ):
            for url in monitoring:
                self.assertEqual(client.get(url).status_code, monitor_status, url)
            for url in audit:
                self.assertEqual(client.get(url).status_code, audit_status, url)

    def test_history_is_left_out_without_the_audit_permission(self) -> None:
        url = f'{ADMIN}imports/{self.failed_import()}/'

        self.assertIsNone(self.support.get(url).json()['events'])
        self.assertEqual(len(self.admin.get(url).json()['events']), 3)

    def test_administrators_cannot_use_member_endpoints(self) -> None:
        uuid = self.failed_import()

        self.assertEqual(self.admin.get('/api/v1/member/account/').status_code, 404)
        self.assertEqual(self.admin.get(f'/api/v1/member/imports/{uuid}/').status_code, 404)
        self.assertEqual(self.admin.post(f'/api/v1/member/imports/{uuid}/retry/').status_code, 404)

    def test_monitoring_is_read_only(self) -> None:
        for method in ('post', 'put', 'patch', 'delete'):
            response = getattr(self.admin, method)(f'{ADMIN}imports/')
            self.assertEqual(response.status_code, 405)

    def test_no_member_data_is_returned(self) -> None:
        data = self.ready()
        saved = self.review(data, closing_balance_cents=1).json()
        self.assertEqual(self.confirm(saved, list(self.keys(saved))).status_code, 200)

        text = json.dumps([
            self.admin.get(f'{ADMIN}{path}').json()
            for path in ('imports/overview/', 'imports/', f"imports/{data['uuid']}/", 'audit-events/')
        ])

        for secret in (
            'sarah', 'Synthetic Super Fund', 'statement.pdf', '128,750', '12875000', '13977545',
            'Salary sacrifice',
        ):
            self.assertNotIn(secret, text)

    def test_me_describes_the_role(self) -> None:
        keys = ('has_member_account', 'can_monitor_imports', 'can_view_import_audit')
        for client, expected in (
            (self.client, (True, False, False)),
            (self.support, (False, True, False)),
            (self.admin, (False, True, True)),
        ):
            data = client.get('/api/v1/me/').json()
            self.assertEqual(tuple(data[key] for key in keys), expected)
        self.assertEqual(APIClient().get('/api/v1/me/').status_code, 401)


class AdminMonitoringTests(AdminTestCase):
    def test_a_failure_can_be_diagnosed(self) -> None:
        uuid = self.failed_import()

        overview = self.admin.get(f'{ADMIN}imports/overview/').json()
        self.assertEqual(overview['counts']['failed'], 1)
        self.assertEqual(
            [(row['code'], row['count']) for row in overview['failures']], [('not_a_statement', 1)])

        data = self.admin.get(f'{ADMIN}imports/{uuid}/').json()
        self.assertEqual((data['status'], data['attempts']), ('failed', 1))
        self.assertEqual(data['failure']['code'], 'not_a_statement')
        self.assertTrue(data['file_stored'])
        self.assertIsNone(data['extraction'])
        self.assertEqual(
            [(event['type'], event['note']) for event in data['events']],
            [
                ('uploaded', ''),
                ('processing_started', 'Attempt 1'),
                ('failed', data['failure']['message']),
            ])

    def test_an_incomplete_review_shows_what_is_open(self) -> None:
        data = self.ready([line for line in CLEAN if not line.startswith('Fees')])

        detail = self.admin.get(f"{ADMIN}imports/{data['uuid']}/").json()

        self.assertGreater(detail['open_issues']['errors'], 0)
        fields = {field['name']: field['found'] for field in detail['extraction']['fields']}
        self.assertEqual(tuple(fields), SCALAR_FIELDS)
        self.assertFalse(fields['fees_cents'])
        self.assertTrue(fields['closing_balance_cents'])
        self.assertEqual(detail['extraction']['transactions'], 10)

    def test_views_filter_by_status(self) -> None:
        failed = self.failed_import()
        waiting = self.upload().json()['uuid']

        def ids(view: str) -> list[str]:
            rows = self.admin.get(f'{ADMIN}imports/?view={view}').json()['results']
            return [row['uuid'] for row in rows]

        self.assertEqual(ids('all'), [waiting, failed])
        self.assertEqual(ids('failed'), [failed])
        self.assertEqual(ids('incomplete'), [waiting])
        self.assertEqual(ids('confirmed'), [])
        self.assertEqual(self.admin.get(f'{ADMIN}imports/?view=other').status_code, 400)

    def test_lists_are_paged(self) -> None:
        StatementImport.objects.bulk_create([
            StatementImport(account=self.account, size_bytes=1, sha256=f'{number:064}')
            for number in range(PAGE + 1)
        ])

        first = self.admin.get(f'{ADMIN}imports/').json()
        self.assertEqual(len(first['results']), PAGE)
        self.assertIsNone(first['previous'])
        last = self.admin.get(f'{ADMIN}imports/', {'cursor': first['next']}).json()
        self.assertEqual(len(last['results']), 1)
        self.assertIsNone(last['next'])
        self.assertNotIn(last['results'][0], first['results'])
        self.assertEqual(
            self.admin.get(f'{ADMIN}imports/', {'cursor': last['previous']}).json()['results'],
            first['results'])

    def test_audit_events_are_paged_without_exposing_primary_keys(self) -> None:
        self.upload()
        item = StatementImport.objects.get()
        StatementImportEvent.objects.bulk_create([
            StatementImportEvent(statement_import=item, type='uploaded') for _ in range(PAGE)
        ])

        first = self.admin.get(f'{ADMIN}audit-events/').json()
        last = self.admin.get(f'{ADMIN}audit-events/', {'cursor': first['next']}).json()

        self.assertEqual((len(first['results']), len(last['results'])), (PAGE, 1))
        self.assertEqual(first['results'][0]['import_id'], str(item.uuid))
        position = parse_qs(b64decode(first['next']).decode())['p'][0]
        self.assertIsNotNone(parse_datetime(position))

    def test_invalid_cursors_are_refused(self) -> None:
        for cursor in ('x', 'é', b64encode(b'p=yesterday').decode()):
            for url in (f'{ADMIN}imports/', f'{ADMIN}audit-events/'):
                with self.subTest(cursor=cursor, url=url):
                    response = self.admin.get(url, {'cursor': cursor})
                    self.assertEqual(response.status_code, 400)
                    self.assertEqual(response.json()['detail'], 'Invalid cursor.')

    def test_a_missing_worker_is_noticed(self) -> None:
        self.upload()
        self.assertFalse(self.admin.get(f'{ADMIN}imports/overview/').json()['worker_delayed'])

        StatementImport.objects.update(updated_at=timezone.now() - timedelta(minutes=6))

        self.assertTrue(self.admin.get(f'{ADMIN}imports/overview/').json()['worker_delayed'])

    def test_unknown_imports_are_not_found(self) -> None:
        self.assertEqual(self.admin.get(f'{ADMIN}imports/nothing/').status_code, 404)


class SeedAdminsTests(ImportTestCase):
    @override_settings(DEBUG=True)
    def test_a_strong_password_must_be_chosen(self) -> None:
        for password in ('', 'password'):
            with self.subTest(password=password), override_settings(DEMO_PASSWORD=password):
                with self.assertRaisesMessage(CommandError, 'DEMO_PASSWORD'):
                    call_command('seed_admins')
        self.assertFalse(get_user_model().objects.filter(username='admin-synthetic').exists())

    def test_only_for_development(self) -> None:
        with self.assertRaises(CommandError):
            call_command('seed_admins')
        with override_settings(DEBUG=True, DEMO_PASSWORD=token_urlsafe()):
            call_command('seed_admins', stdout=StringIO())
            call_command('seed_admins', stdout=StringIO())

        admin = get_user_model().objects.get(username='admin-synthetic')
        self.assertEqual([group.name for group in admin.groups.all()], ['Import administrator'])
        self.assertFalse(admin.is_staff or admin.is_superuser)
