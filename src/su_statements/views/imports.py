from rest_framework.parsers import MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from su_accounts.permissions import CanViewOrChangeAccount
from su_accounts.requests import MemberRequest
from su_statements.models import StatementImport
from su_statements.serializers.imports import (
    ConfirmSerializer,
    ImportDetailSerializer,
    ImportSummarySerializer,
    ReviewSerializer,
)
from su_statements.services import imports


def detail_response(item: StatementImport, status: int = 200) -> Response:
    serializer = ImportDetailSerializer(item, context={'issues': imports.get_issues(item)})
    return Response(serializer.data, status=status)


class ImportListView(APIView):
    permission_classes = [IsAuthenticated, CanViewOrChangeAccount]
    parser_classes = [MultiPartParser]

    def get(self, request: MemberRequest) -> Response:
        items = imports.list_imports(request.member_account)
        return Response(ImportSummarySerializer(items, many=True).data)

    def post(self, request: MemberRequest) -> Response:
        item = imports.create_import(request.member_account, request.user, request.FILES.get('file'))
        return detail_response(item, status=201)


class ImportDetailView(APIView):
    permission_classes = [IsAuthenticated, CanViewOrChangeAccount]

    def get(self, request: MemberRequest, public_id: str) -> Response:
        return detail_response(imports.get_import(request.member_account, public_id))


class ImportReviewView(APIView):
    permission_classes = [IsAuthenticated, CanViewOrChangeAccount]

    def put(self, request: MemberRequest, public_id: str) -> Response:
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return detail_response(imports.save_review(
            request.member_account, request.user, public_id,
            revision=serializer.validated_data['revision'],
            values=serializer.to_values(),
        ))


class ImportConfirmView(APIView):
    permission_classes = [IsAuthenticated, CanViewOrChangeAccount]

    def post(self, request: MemberRequest, public_id: str) -> Response:
        serializer = ConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return detail_response(imports.confirm_import(
            request.member_account, request.user, public_id,
            revision=serializer.validated_data['revision'],
            acknowledged=serializer.validated_data['acknowledged_warnings'],
        ))


class ImportRetryView(APIView):
    permission_classes = [IsAuthenticated, CanViewOrChangeAccount]

    def post(self, request: MemberRequest, public_id: str) -> Response:
        return detail_response(imports.retry_import(request.member_account, request.user, public_id))


class ImportDiscardView(APIView):
    permission_classes = [IsAuthenticated, CanViewOrChangeAccount]

    def post(self, request: MemberRequest, public_id: str) -> Response:
        return detail_response(imports.discard_import(request.member_account, request.user, public_id))
