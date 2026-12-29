from typing import Any

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import MemberAccount
from .services.accounts import grant_owner_access


@receiver(post_save, sender=MemberAccount)
def grant_access_to_new_owner(
    instance: MemberAccount, created: bool, raw: bool, **kwargs: Any,
) -> None:
    if created and not raw:
        grant_owner_access(instance)
