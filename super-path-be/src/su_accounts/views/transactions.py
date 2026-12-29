from datetime import date

from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from su_accounts.constants.transactions import TransactionCategory
from su_accounts.permissions import CanViewAccount
from su_accounts.requests import MemberRequest
from su_accounts.serializers.transactions import TransactionSerializer
from su_accounts.services.transactions import get_member_transactions
from su_accounts.validations.transaction_filters import InvalidTransactionFilter
from sucore.pagination import CURSOR_PARAMETER, page_schema, paged_response


class TransactionViewSet(ViewSet):
    permission_classes = [IsAuthenticated, CanViewAccount]

    @extend_schema(
        parameters=[
            OpenApiParameter('category', str, enum=TransactionCategory.values),
            OpenApiParameter('start', date),
            OpenApiParameter('end', date),
            CURSOR_PARAMETER,
        ],
        responses=page_schema(TransactionSerializer),
    )
    def list(self, request: MemberRequest) -> Response:
        try:
            transactions = get_member_transactions(
                request.member_account,
                category=request.query_params.get('category'),
                start=request.query_params.get('start'),
                end=request.query_params.get('end'),
            )
        except InvalidTransactionFilter as exc:
            return Response({'detail': str(exc)}, status=400)

        return paged_response(request, transactions, TransactionSerializer)
