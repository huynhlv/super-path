import os
import subprocess
import sys

from django.conf import settings
from django.test import SimpleTestCase


class StartupTests(SimpleTestCase):
    """Settings are read once, so each case starts a new process."""

    def start(self, code: str, **changes: str) -> 'subprocess.CompletedProcess[str]':
        env = {key: value for key, value in os.environ.items() if key != 'DJANGO_SETTINGS_MODULE'}
        return subprocess.run(
            [sys.executable, '-c', code], cwd=settings.BASE_DIR / 'src', env=env | changes,
            capture_output=True, text=True, check=False,
        )

    def test_servers_use_production_settings_unless_told_otherwise(self) -> None:
        for module in ('wsgi', 'asgi'):
            with self.subTest(module=module):
                result = self.start(
                    f'import sucore.{module}\n'
                    'from django.conf import settings as s\n'
                    'print(s.DEBUG, s.AUTH_REFRESH_COOKIE_SECURE, s.SESSION_COOKIE_SECURE)',
                    DEBUG='true',
                )
                self.assertEqual(result.stdout.strip(), 'False True True', result.stderr)
