from typing import Any

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.validators import ASCIIUsernameValidator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers


class RegisterSerializer(serializers.Serializer[Any]):
    # Plain letters only, so that two usernames cannot look the same.
    username = serializers.CharField(max_length=150, validators=[ASCIIUsernameValidator(
        message=_('Use only unaccented letters, numbers and @ . + - _'))])
    # Surrounding spaces are removed, as they are at sign-in.
    password = serializers.CharField(max_length=128, write_only=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        try:
            validate_password(attrs['password'], User(username=attrs['username']))
        except DjangoValidationError as exc:
            raise serializers.ValidationError({'password': exc.messages}) from exc
        return attrs
