from django.apps import AppConfig


class SuAuthConfig(AppConfig):
    name = 'su_auth'
    verbose_name = 'SuperPath Authentication'

    def ready(self) -> None:
        from . import schema  # noqa: F401  Registers itself.
