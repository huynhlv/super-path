from typing import Any

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand, CommandError

ADMINS = {
    'admin-synthetic': 'Import administrator',
    'support-synthetic': 'Import support',
}


class Command(BaseCommand):
    help = 'Create synthetic administrators for the demo. Does not touch member data.'

    def handle(self, *args: Any, **options: Any) -> None:
        # The password is public, so it must never exist on a real server.
        if not settings.DEBUG:
            raise CommandError('Demo administrators can only be created when DEBUG is on.')
        for username, role in ADMINS.items():
            user, _ = User.objects.get_or_create(username=username)
            user.set_password('Synthetic-Password-123')
            user.save()
            user.groups.set([Group.objects.get(name=role)])
        self.stdout.write(self.style.SUCCESS(f'Synthetic administrators ready: {", ".join(ADMINS)}'))
