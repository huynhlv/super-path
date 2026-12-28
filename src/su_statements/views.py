from rest_framework.parsers import MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from sucore.requests import AuthenticatedRequest

from . import services
from .models import StatementImport
from .serializers import (
    ConfirmSerializer,
    ImportDetailSerializer,
    ImportSummarySerializer,
    ReviewSerializer,
)


def detail_response(item: StatementImport, status: int = 200) -> Response:
    serializer = ImportDetailSerializer(item, context={'issues': services.get_issues(item)})
    return Response(serializer.data, status=status)


class ImportListView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser]

    def get(self, request: AuthenticatedRequest) -> Response:
        imports = services.list_imports(request.user)
        return Response(ImportSummarySerializer(imports, many=True).data)

    def post(self, request: AuthenticatedRequest) -> Response:
        item = services.create_import(request.user, request.FILES.get('file'))
        return detail_response(item, status=201)


class ImportDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request: AuthenticatedRequest, public_id: str) -> Response:
        return detail_response(services.get_import(request.user, public_id))


class ImportReviewView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request: AuthenticatedRequest, public_id: str) -> Response:
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return detail_response(services.save_review(
            request.user, public_id,
            revision=serializer.validated_data['revision'],
            values=serializer.to_values(),
        ))


class ImportConfirmView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request: AuthenticatedRequest, public_id: str) -> Response:
        serializer = ConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return detail_response(services.confirm_import(
            request.user, public_id,
            revision=serializer.validated_data['revision'],
            acknowledged=serializer.validated_data['acknowledged_warnings'],
        ))


class ImportRetryView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request: AuthenticatedRequest, public_id: str) -> Response:
        return detail_response(services.retry_import(request.user, public_id))


class ImportDiscardView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request: AuthenticatedRequest, public_id: str) -> Response:
        return detail_response(services.discard_import(request.user, public_id))
