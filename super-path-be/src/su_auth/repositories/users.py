from django.contrib.auth.models import User


def username_is_taken(username: str) -> bool:
    """Ignores case, so that nobody can pass for another member."""
    return User.objects.filter(username__iexact=username).exists()


def create_user(username: str, password: str) -> User:
    return User.objects.create_user(username=username, password=password)
