from typing import Any

from django.core.management import call_command
from django.core.management.base import BaseCommand

from su_auth.services.cleanup import delete_expired_auth_state


class Command(BaseCommand):
    help = 'Delete expired tokens, sessions and sign-in attempts. Schedule daily.'

    def handle(self, *args: Any, **options: Any) -> None:
        call_command('flushexpiredtokens')
        delete_expired_auth_state()
        self.stdout.write(self.style.SUCCESS('Expired authentication state deleted'))
