from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .services import clear_login_attempts, register_login_attempt, start_session


class LoginSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        username = attrs[self.username_field]
        register_login_attempt(username)
        data = super().validate(attrs)
        clear_login_attempts(username)
        return data

    @classmethod
    def get_token(cls, user):
        return start_session(user)
