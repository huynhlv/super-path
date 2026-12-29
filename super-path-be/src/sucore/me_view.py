from typing import Any

from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from su_accounts.repositories import accounts
from su_statements.constants.permissions import AUDIT, MONITOR
from sucore.requests import AuthenticatedRequest


class MeSerializer(serializers.Serializer[Any]):
    has_member_account = serializers.BooleanField()
    can_monitor_imports = serializers.BooleanField()
    can_view_import_audit = serializers.BooleanField()


class MeViewSet(ViewSet):
    """What the web app may offer the user. It decides which links to show;
    every endpoint still checks its own permission."""

    permission_classes = [IsAuthenticated]

    @extend_schema(responses=MeSerializer)
    @action(detail=False, methods=['get'])
    def me(self, request: AuthenticatedRequest) -> Response:
        return Response(MeSerializer({
            'has_member_account': accounts.exists_for_user(request.user),
            'can_monitor_imports': request.user.has_perm(MONITOR),
            'can_view_import_audit': request.user.has_perm(AUDIT),
        }).data)
