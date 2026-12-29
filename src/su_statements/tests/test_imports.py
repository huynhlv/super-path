from copy import deepcopy
from datetime import date, timedelta
from io import StringIO
from typing import Any
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.storage import InMemoryStorage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import CommandError, call_command
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.utils import timezone
from guardian.shortcuts import remove_perm
from rest_framework.test import APIClient

from su_accounts.models import MemberAccount, Statement, Transaction
from su_accounts.constants.permissions import CHANGE_ACCOUNT, VIEW_ACCOUNT
from su_statements.models import StatementImport, StatementImportEvent
from su_statements.services import worker
from su_statements.services.pdf_text import PdfTextError, read_pdf_text
from sucore.hashids import decode_id

from .pdfs import CLEAN, SAMPLES, UNCLEAR, make_pdf

URL = '/api/v1/member/imports/'


class ImportTestCase(TestCase):
    def setUp(self) -> None:
        # The field looks its storage up once, at import, so settings come too late.
        self.storage = InMemoryStorage()
        self.enterContext(patch.object(
            StatementImport._meta.get_field('file'), 'storage', self.storage))
        self.user, self.account, self.client = self.make_member('sarah-synthetic')

    def make_member(self, username: str) -> tuple[Any, MemberAccount, APIClient]:
        user = get_user_model().objects.create_user(username=username)
        account = MemberAccount.objects.create(
            user=user,
            fund_name='Synthetic Super Fund',
            opening_balance_cents=12500000,
            closing_balance_cents=12875000,
            statement_period_start=date(2025, 1, 1),
            statement_period_end=date(2025, 6, 30),
        )
        client = APIClient()
        client.force_authenticate(user)
        return user, account, client

    def upload(self, content: bytes | None = None, name: str = 'statement.pdf') -> Any:
        content = make_pdf(CLEAN) if content is None else content
        return self.client.post(URL, {'file': SimpleUploadedFile(name, content)}, format='multipart')

    def ready(self, lines: list[str] = CLEAN) -> dict[str, Any]:
        """Upload and process a statement, up to review."""
        path = f"{URL}{self.upload(make_pdf(lines)).json()['public_id']}/"
        call_command('process_imports', once=True)
        data: dict[str, Any] = self.client.get(path).json()
        self.assertEqual(data['status'], 'review_required')
        return data

    def act(self, data: dict[str, Any], action: str, body: Any = None) -> Any:
        method = self.client.put if action == 'review' else self.client.post
        return method(f"{URL}{data['public_id']}/{action}/", body or {}, format='json')

    def review(self, data: dict[str, Any], **changes: Any) -> Any:
        return self.act(data, 'review', {
            'revision': data['revision'], 'values': {**data['reviewed'], **changes}})

    def confirm(self, data: dict[str, Any], acknowledged: list[str] | None = None) -> Any:
        return self.act(data, 'confirm', {
            'revision': data['revision'], 'acknowledged_warnings': acknowledged or []})

    def keys(self, data: dict[str, Any]) -> set[str]:
        return {issue['key'] for issue in data['issues']}


class UploadTests(ImportTestCase):
    def test_upload_is_queued_with_a_hashid(self) -> None:
        response = self.upload()

        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data['status'], 'queued')
        self.assertNotIn('id', data)
        item = StatementImport.objects.get()
        self.assertEqual(decode_id(data['public_id']), item.pk)
        self.assertNotIn('statement', item.file.name or '')

    def test_wrong_files_are_rejected_and_not_stored(self) -> None:
        pdf = make_pdf(CLEAN)
        for name, content in (
            ('statement.txt', pdf), ('statement.pdf', b'MZ not a pdf'), ('statement.pdf', b''),
        ):
            with self.subTest(name=name, content=content[:5]):
                self.assertEqual(self.upload(content, name).status_code, 400)
        with self.settings(STATEMENT_MAX_UPLOAD_BYTES=len(pdf) - 1):
            self.assertEqual(self.upload(pdf).status_code, 400)
        self.assertEqual(self.client.post(URL, {}, format='multipart').status_code, 400)
        self.assertFalse(StatementImport.objects.exists())
        self.assertEqual(self.storage.listdir('')[1], [])

    def test_same_file_is_accepted_again_only_after_discarding(self) -> None:
        first = self.upload().json()

        self.assertEqual(self.upload().json()['code'], 'duplicate_file')
        self.assertEqual(len(self.storage.listdir('')[1]), 1)
        self.act(first, 'discard')
        self.assertEqual(self.upload().status_code, 201)

    def test_failed_save_leaves_no_file_behind(self) -> None:
        with patch.object(StatementImportEvent.objects, 'create', side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.upload()

        self.assertFalse(StatementImport.objects.exists())
        self.assertEqual(self.storage.listdir('')[1], [])


class AccessTests(ImportTestCase):
    def test_sign_in_is_required(self) -> None:
        self.assertEqual(APIClient().get(URL).status_code, 401)
        self.assertEqual(APIClient().post(URL).status_code, 401)

    def test_another_members_import_is_not_found(self) -> None:
        data = self.ready()
        self.client = self.make_member('other-synthetic')[2]

        self.assertEqual(self.client.get(URL).json(), [])
        self.assertEqual(self.client.get(f"{URL}{data['public_id']}/").status_code, 404)
        self.assertEqual(self.review(data).status_code, 404)
        for action in ('retry', 'discard'):
            self.assertEqual(self.act(data, action).status_code, 404)
        self.assertEqual(self.confirm(data).status_code, 404)

    def test_a_member_account_is_needed(self) -> None:
        data = self.ready()
        self.assertEqual(APIClient().get(URL).status_code, 401)
        self.client = APIClient()
        self.client.force_authenticate(get_user_model().objects.create_user('no-account'))

        self.assertEqual(self.client.get(URL).status_code, 404)
        self.assertEqual(self.upload().status_code, 404)
        self.assertEqual(self.client.get(f"{URL}{data['public_id']}/").status_code, 404)

    def test_primary_keys_are_not_accepted(self) -> None:
        self.upload()
        pk = StatementImport.objects.get().pk

        self.assertEqual(self.client.get(f'{URL}{pk}/').status_code, 404)

    def test_object_permissions_are_enforced(self) -> None:
        data = self.ready()
        remove_perm(CHANGE_ACCOUNT, self.user, self.account)

        self.assertEqual(self.client.get(URL).status_code, 200)
        self.assertEqual(self.upload().status_code, 403)
        self.assertEqual(self.review(data).status_code, 403)
        for action in ('retry', 'discard'):
            self.assertEqual(self.act(data, action).status_code, 403)
        self.assertEqual(self.confirm(data).status_code, 403)
        remove_perm(VIEW_ACCOUNT, self.user, self.account)
        self.assertEqual(self.client.get(URL).status_code, 403)


class ProcessingTests(ImportTestCase):
    def failure_of(self, content: bytes) -> str:
        path = f"{URL}{self.upload(content).json()['public_id']}/"
        call_command('process_imports', once=True)
        data = self.client.get(path).json()
        self.assertEqual(data['status'], 'failed')
        self.assertTrue(data['failure']['message'])
        self.assertIsNone(data['reviewed'])
        code: str = data['failure']['code']
        return code

    def test_unusable_pdfs_fail_with_a_reason(self) -> None:
        with self.settings(STATEMENT_MAX_PAGES=2):
            for content, code in (
                (make_pdf(CLEAN, password='secret'), 'encrypted'),
                (b'%PDF-1.4 broken', 'unreadable'),
                (make_pdf([]), 'no_text'),
                (make_pdf(['Invoice', 'Total $20.00']), 'not_a_statement'),
                (make_pdf(CLEAN, pages=3), 'too_many_pages'),
            ):
                with self.subTest(code=code):
                    self.assertEqual(self.failure_of(content), code)

    def test_sample_files_behave_as_documented(self) -> None:
        # Outcomes promised by samples/README.md.
        expected = {
            'synthetic-statement-2025-h2.pdf': ('review_required', None),
            'synthetic-statement-2026-h1-unclear.pdf': ('review_required', None),
            'synthetic-invoice.pdf': ('failed', 'not_a_statement'),
            'synthetic-scan.pdf': ('failed', 'no_text'),
            'synthetic-password-protected.pdf': ('failed', 'encrypted'),
        }
        self.assertEqual({path.name for path in SAMPLES.glob('*.pdf')}, set(expected))
        for name in expected:
            self.assertEqual(self.upload((SAMPLES / name).read_bytes(), name).status_code, 201)
        call_command('process_imports', once=True)

        outcomes = {
            item['original_filename']: (item['status'], (item['failure'] or {}).get('code'))
            for item in self.client.get(URL).json()
        }
        self.assertEqual(outcomes, expected)

    def test_extraction_is_stopped_after_the_time_limit(self) -> None:
        with self.assertRaises(PdfTextError) as caught:
            read_pdf_text(make_pdf(CLEAN), max_pages=5, timeout=0.001)
        self.assertEqual(caught.exception.code, 'timeout')

    def test_failed_import_can_be_retried(self) -> None:
        with patch.object(worker, 'read_pdf_text', side_effect=PdfTextError('timeout')):
            self.assertEqual(self.failure_of(make_pdf(CLEAN)), 'timeout')
        data = self.client.get(URL).json()[0]

        response = self.act(data, 'retry')
        call_command('process_imports', once=True)

        self.assertEqual((response.json()['status'], response.json()['failure']), ('queued', None))
        events = self.client.get(f"{URL}{data['public_id']}/").json()['events']
        self.assertEqual([event['type'] for event in events], [
            'uploaded', 'processing_started', 'failed', 'retried', 'processing_started', 'extracted'])
        self.assertEqual([e['by_member'] for e in events], [True, False, False, True, False, False])

    def test_unexpected_error_does_not_log_statement_text(self) -> None:
        with (
            patch.object(worker, 'parse_statement', side_effect=ValueError('$139,775.45')),
            self.assertLogs('su_statements.services.worker') as logs,
        ):
            self.assertEqual(self.failure_of(make_pdf(CLEAN)), 'internal')
        self.assertNotIn('139', ''.join(logs.output))

    def test_import_of_a_dead_worker_can_be_retried(self) -> None:
        self.upload()
        claimed = worker.claim_next_import()
        assert claimed
        StatementImport.objects.update(processing_started_at=timezone.now() - timedelta(hours=1))

        worker.fail_stale_imports()
        worker.process_import(claimed)  # The late result is ignored.

        item = StatementImport.objects.get()
        self.assertEqual((item.status, item.failure_code), ('failed', 'interrupted'))

    def test_discarding_during_processing_wins(self) -> None:
        data = self.upload().json()
        claimed = worker.claim_next_import()
        assert claimed

        self.assertEqual(self.act(data, 'discard').status_code, 200)
        worker.process_import(claimed)

        self.assertEqual(StatementImport.objects.get().status, 'discarded')


class ReviewTests(ImportTestCase):
    def test_clean_statement_has_no_issues(self) -> None:
        data = self.ready()

        self.assertEqual(data['issues'], [])
        self.assertEqual(data['extracted']['fields']['fees_cents']['raw'], '$185.00')
        self.assertEqual(data['reviewed'], data['normalised'])

    def test_corrections_do_not_touch_the_extraction(self) -> None:
        data = self.ready()

        saved = self.review(data, closing_balance_cents=1).json()

        self.assertEqual(saved['reviewed']['closing_balance_cents'], 1)
        self.assertEqual(saved['normalised'], data['normalised'])
        self.assertEqual(saved['extracted'], data['extracted'])
        self.assertEqual(self.keys(saved), {'balance_mismatch:closing_balance_cents'})
        event = StatementImportEvent.objects.get(type='reviewed')
        self.assertEqual(event.details, {'changed_fields': ['closing_balance_cents']})
        self.assertEqual(event.actor, self.user)

    def test_stale_review_is_refused(self) -> None:
        data = self.ready()
        self.review(data, closing_balance_cents=1)

        self.assertEqual(self.review(data, closing_balance_cents=2).status_code, 409)
        self.assertEqual(self.confirm(data).status_code, 409)

    def test_values_are_validated(self) -> None:
        data = self.ready()
        row = data['reviewed']['transactions'][0]
        for changes in (
            {'closing_balance_cents': 10.5},
            {'closing_balance_cents': 10**12},
            {'period_start': '2025-02-31'},
            {'transactions': [{**row, 'category': 'gift'}]},
            {'transactions': [{**row, 'amount_cents': 2**31}]},
            {'transactions': [row] * 501},
        ):
            with self.subTest(changes=str(changes)[:60]):
                self.assertEqual(self.review(data, **changes).status_code, 400)

    def test_account_and_period_rules(self) -> None:
        data = self.ready()
        for changes, key in (
            ({'fund_name': 'Another Fund'}, 'different_fund:fund_name'),
            ({'opening_balance_cents': 5}, 'opening_balance_mismatch:opening_balance_cents'),
            ({'opening_balance_cents': -5}, 'negative_balance:opening_balance_cents'),
            ({'period_start': '2025-06-30'}, 'period_overlap:period_start'),
            ({'period_end': '2025-07-01'}, 'period_order:period_end'),
            ({'period_end': '2025-12-30'}, 'outside_period:transactions.9.date'),
            ({'fees_cents': 18500}, 'unusual_sign:fees_cents'),
            ({'fees_cents': -1}, 'total_mismatch:fees_cents'),
            ({'insurance_cents': None}, 'required:insurance_cents'),
            ({'transactions': data['reviewed']['transactions'] * 2}, 'duplicate:transactions.10'),
        ):
            with self.subTest(key=key):
                data = self.client.get(f"{URL}{data['public_id']}/").json()
                original = data['normalised']
                saved = self.review(data, **{**original, **changes}).json()
                self.assertIn(key, self.keys(saved))


class ConfirmTests(ImportTestCase):
    def test_confirming_updates_the_account(self) -> None:
        response = self.confirm(self.ready())

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'confirmed')
        account = self.client.get('/api/v1/member/account/').json()
        self.assertEqual(account['closing_balance_cents'], 13977545)
        self.assertEqual(account['statement_period'], {'start': '2025-07-01', 'end': '2025-12-31'})
        self.assertEqual(account['totals']['fees_cents'], -18500)
        item = StatementImport.objects.get()
        assert item.statement
        self.assertEqual(item.statement.transactions.count(), 10)
        self.assertIn('$139,775.45', item.raw_text)

    def test_confirmed_import_is_final(self) -> None:
        data = self.ready()
        self.confirm(data)

        self.assertEqual(self.confirm(data).status_code, 409)
        self.assertEqual(self.review(data).status_code, 409)
        for action in ('retry', 'discard'):
            self.assertEqual(self.act(data, action).status_code, 409)
        self.assertEqual(Statement.objects.count(), 1)

    def test_unclear_statement_cannot_be_confirmed_silently(self) -> None:
        MemberAccount.objects.update(
            closing_balance_cents=13977545, statement_period_end=date(2025, 12, 31))
        data = self.ready(UNCLEAR)
        everything = list(self.keys(data))
        self.assertIn('required:insurance_cents', everything)
        self.assertIn('required:transactions.4.category', everything)
        self.assertIn('ambiguous:closing_balance_cents', everything)

        # Acknowledging does not get past an error.
        blocked = self.confirm(data, everything)
        self.assertEqual((blocked.status_code, blocked.json()['code']), (409, 'has_errors'))

        rows = deepcopy(data['reviewed']['transactions'])
        rows[4]['category'] = 'insurance'
        saved = self.review(data, insurance_cents=-10500, transactions=rows).json()
        self.assertEqual(self.keys(saved), {'ambiguous:closing_balance_cents', 'unread_rows:transactions'})
        blocked = self.confirm(saved, ['unread_rows:transactions'])
        self.assertEqual(blocked.json()['code'], 'unacknowledged_warnings')
        self.assertFalse(Statement.objects.exists())

        self.assertEqual(self.confirm(saved, list(self.keys(saved))).status_code, 200)
        event = StatementImportEvent.objects.get(type='confirmed')
        self.assertEqual(set(event.details['acknowledged_warnings']), self.keys(saved))

    def test_failure_part_way_changes_nothing(self) -> None:
        data = self.ready()
        with patch.object(Transaction.objects, 'bulk_create', side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.confirm(data)

        self.assertFalse(Statement.objects.exists())
        self.account.refresh_from_db()
        self.assertEqual(self.account.closing_balance_cents, 12875000)
        self.assertEqual(self.confirm(data).status_code, 200)

    def test_same_period_cannot_be_confirmed_twice(self) -> None:
        first, second = self.ready(), self.ready([*CLEAN, 'Copy'])

        self.assertEqual(self.confirm(first).status_code, 200)
        blocked = self.confirm(second)

        self.assertEqual(blocked.status_code, 409)
        self.assertIn('period_overlap:period_start', self.keys(blocked.json()))

    def test_older_statement_adds_history_only(self) -> None:
        older = [line.replace('2025', '2024') for line in CLEAN]

        self.assertEqual(self.confirm(self.ready(older)).status_code, 200)

        account = self.client.get('/api/v1/member/account/').json()
        self.assertEqual(account['closing_balance_cents'], 12875000)
        self.assertEqual(account['totals']['fees_cents'], 0)
        self.assertEqual(len(self.client.get('/api/v1/member/transactions/').json()['results']), 10)

    def test_database_refuses_confirmed_import_without_statement(self) -> None:
        self.ready()
        with self.assertRaises(IntegrityError), transaction.atomic():
            StatementImport.objects.update(status='confirmed')

    def test_member_with_confirmed_import_can_be_deleted(self) -> None:
        self.confirm(self.ready())

        self.user.delete()

        self.assertFalse(StatementImport.objects.exists())

    def test_demo_seed_is_only_for_development(self) -> None:
        member, _ = get_user_model().objects.get_or_create(username='sarah-synthetic')
        password = member.password

        with self.assertRaises(CommandError):
            call_command('seed_demo', stdout=StringIO())

        member.refresh_from_db()
        self.assertEqual(member.password, password)

    @override_settings(DEBUG=True)
    def test_demo_seed_clears_earlier_imports(self) -> None:
        self.confirm(self.ready())

        call_command('seed_demo', stdout=StringIO())

        self.assertFalse(StatementImport.objects.exists())
        self.assertEqual(self.storage.listdir('')[1], [])
        self.assertEqual(self.confirm(self.ready()).status_code, 200)

    def test_discard_deletes_the_pdf_and_keeps_the_audit(self) -> None:
        data = self.ready()
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.act(data, 'discard').status_code, 200)

        self.assertEqual(self.storage.listdir('')[1], [])
        self.assertEqual(self.client.get(URL).json(), [])
        self.assertEqual(StatementImportEvent.objects.last().type, 'discarded')  # type: ignore[union-attr]

    def test_audit_events_cannot_be_changed(self) -> None:
        self.upload()
        event = StatementImportEvent.objects.get()
        with self.assertRaises(TypeError):
            event.save()
