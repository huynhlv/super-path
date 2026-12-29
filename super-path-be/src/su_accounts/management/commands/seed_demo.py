from datetime import date
from typing import Any

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from su_accounts.models import MemberAccount, Transaction
from su_accounts.services.accounts import grant_owner_access


class Command(BaseCommand):
    help = 'Create or reset synthetic member account demo data'

    def handle(self, *args: Any, **options: Any) -> None:
        # The password is public, so it must never exist on a real server.
        if not settings.DEBUG:
            raise CommandError('The demo member can only be created when DEBUG is on.')
        User = get_user_model()
        user, _ = User.objects.update_or_create(
            username='sarah-synthetic',
            defaults={
                'first_name': 'Sarah',
                'last_name': 'Member',
            },
        )
        user.set_password('Synthetic-Password-123')
        user.save()

        account, _ = MemberAccount.objects.update_or_create(
            user=user,
            defaults={
                'fund_name': 'Synthetic Super Fund',
                'opening_balance_cents': 12500000,
                'closing_balance_cents': 12875000,
                'statement_period_start': date(2025, 1, 1),
                'statement_period_end': date(2025, 6, 30),
            },
        )
        grant_owner_access(account)
        for item in account.statement_imports.all():
            item.file.delete(save=False)
            item.delete()
        account.statements.all().delete()
        account.transactions.all().delete()

        transactions = [
            ('2025-01-31', 'employer_contribution', 'January employer contribution', 125000),
            ('2025-02-28', 'employer_contribution', 'February employer contribution', 125000),
            ('2025-03-31', 'employee_contribution', 'Salary sacrifice contribution', 80000),
            ('2025-04-30', 'investment_earning', 'Investment earnings', 140000),
            ('2025-05-31', 'fee', 'Administration and investment fees', -18500),
            ('2025-06-30', 'insurance', 'Insurance premium', -42000),
        ]
        for date_text, category, description, amount_cents in transactions:
            Transaction.objects.create(
                account=account,
                date=date.fromisoformat(date_text),
                category=category,
                description=description,
                amount_cents=amount_cents,
            )

        self.stdout.write(self.style.SUCCESS('Synthetic demo member ready: sarah-synthetic'))
