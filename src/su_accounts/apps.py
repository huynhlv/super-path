from django.apps import AppConfig


class SuAccountsConfig(AppConfig):
    name = 'su_accounts'
    label = 'accounts'
    verbose_name = 'SuperPath Accounts'

    def ready(self) -> None:
        from . import signals  # noqa: F401
