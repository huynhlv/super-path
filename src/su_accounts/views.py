from django.utils.translation import gettext as _
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from sucore.requests import AuthenticatedRequest

from .serializers import MemberAccountSerializer, TransactionSerializer
from .services import (
    InvalidTransactionFilter,
    get_account_totals,
    get_member_account,
    get_member_transactions,
)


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


class TransactionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request: AuthenticatedRequest) -> Response:
        try:
            transactions = get_member_transactions(
                request.user,
                category=request.query_params.get('category'),
                start=request.query_params.get('start'),
                end=request.query_params.get('end'),
            )
        except InvalidTransactionFilter as exc:
            return Response({'detail': str(exc)}, status=400)

        if transactions is None:
            return Response({'detail': _('No member account is available.')}, status=404)

        return Response(TransactionSerializer(transactions, many=True).data)
