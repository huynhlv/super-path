from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from su_accounts.permissions import CanViewAccount
from su_accounts.requests import MemberRequest
from su_accounts.serializers.accounts import MemberAccountSerializer
from su_accounts.services.accounts import get_account_totals


class MemberAccountView(APIView):
    permission_classes = [IsAuthenticated, CanViewAccount]

    def get(self, request: MemberRequest) -> Response:
        account = request.member_account
        serializer = MemberAccountSerializer(account, context={
            'request': request,
            'totals': get_account_totals(account),
        })
        return Response(serializer.data)
