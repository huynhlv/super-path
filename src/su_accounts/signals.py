from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import MemberAccount
from .services import grant_owner_access


@receiver(post_save, sender=MemberAccount)
def grant_access_to_new_owner(instance, created, raw, **kwargs):
    if created and not raw:
        grant_owner_access(instance)
