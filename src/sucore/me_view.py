from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from su_accounts.models import MemberAccount
from su_statements.admin_services import AUDIT, MONITOR
from sucore.requests import AuthenticatedRequest


class MeView(APIView):
    """What the web app may offer the user. It decides which links to show;
    every endpoint still checks its own permission."""

    permission_classes = [IsAuthenticated]

    def get(self, request: AuthenticatedRequest) -> Response:
        return Response({
            'has_member_account': MemberAccount.objects.filter(user=request.user).exists(),
            'can_monitor_imports': request.user.has_perm(MONITOR),
            'can_view_import_audit': request.user.has_perm(AUDIT),
        })
