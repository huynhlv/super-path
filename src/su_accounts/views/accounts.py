from django.utils.translation import gettext as _
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from su_accounts.serializers.accounts import MemberAccountSerializer
from su_accounts.services.accounts import get_account_totals, get_member_account
from sucore.requests import AuthenticatedRequest


class MemberAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request: AuthenticatedRequest) -> Response:
        account = get_member_account(request.user)
        if account is None:
            return Response({'detail': _('No member account is available.')}, status=404)

        serializer = MemberAccountSerializer(account, context={
            'request': request,
            'totals': get_account_totals(account),
        })
        return Response(serializer.data)
