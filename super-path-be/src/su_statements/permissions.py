"""Who may call the monitoring endpoints. Use after `IsAuthenticated`, so that a
missing sign-in is reported as 401 rather than 403."""
from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from su_statements.constants.permissions import AUDIT, MONITOR


class _HasPermission(BasePermission):
    permission: str

    def has_permission(self, request: Request, view: APIView) -> bool:
        return request.user.has_perm(self.permission)


class CanMonitorImports(_HasPermission):
    permission = MONITOR


class CanViewImportAudit(_HasPermission):
    permission = AUDIT
