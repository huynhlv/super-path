from typing import Any

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from sucore.demo import read_demo_password

ADMINS = {
    'admin-synthetic': 'Import administrator',
    'support-synthetic': 'Import support',
}


class Command(BaseCommand):
    help = 'Create synthetic administrators for the demo. Does not touch member data.'

    def handle(self, *args: Any, **options: Any) -> None:
        password = read_demo_password()
        for username, role in ADMINS.items():
            user, _ = User.objects.get_or_create(username=username)
            user.set_password(password)
            user.save()
            user.groups.set([Group.objects.get(name=role)])
        self.stdout.write(self.style.SUCCESS(f'Synthetic administrators ready: {", ".join(ADMINS)}'))
