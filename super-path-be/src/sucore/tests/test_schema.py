from io import StringIO

from django.conf import settings
from django.core.management import call_command
from django.test import SimpleTestCase


class SchemaTests(SimpleTestCase):
    def test_the_committed_schema_is_up_to_date(self) -> None:
        """The web app's types come from this file."""
        output = StringIO()
        call_command('spectacular', '--validate', '--fail-on-warn', stdout=output)

        committed = (settings.BASE_DIR / 'docs' / 'openapi.yaml').read_text()

        self.assertEqual(
            committed.strip(), output.getvalue().strip(),
            'Run: manage.py spectacular --validate --fail-on-warn --file docs/openapi.yaml')
