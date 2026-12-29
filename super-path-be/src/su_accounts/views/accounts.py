from drf_spectacular.utils import extend_schema
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from su_accounts.permissions import CanViewAccount
from su_accounts.requests import MemberRequest
from su_accounts.serializers.accounts import MemberAccountSerializer
from su_accounts.services.accounts import get_account_totals


class MemberAccountViewSet(ViewSet):
    permission_classes = [IsAuthenticated, CanViewAccount]

    @extend_schema(responses=MemberAccountSerializer)
    @action(detail=False, methods=['get'])
    def account(self, request: MemberRequest) -> Response:
        account = request.member_account
        serializer = MemberAccountSerializer(account, context={
            'request': request,
            'totals': get_account_totals(account),
        })
        return Response(serializer.data)
