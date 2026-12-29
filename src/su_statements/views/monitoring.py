from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from su_statements.permissions import CanMonitorImports, CanViewImportAudit
from su_statements.serializers.monitoring import (
    AdminImportDetailSerializer,
    AdminImportSerializer,
    AuditTrailSerializer,
)
from su_statements.services import monitoring
from sucore.pagination import paged_response
from sucore.requests import AuthenticatedRequest


class AdminImportViewSet(ViewSet):
    permission_classes = [IsAuthenticated, CanMonitorImports]
    lookup_field = 'public_id'

    def list(self, request: AuthenticatedRequest) -> Response:
        rows = monitoring.list_all_imports(view=request.query_params.get('view', 'all'))
        return paged_response(request, rows, AdminImportSerializer)

    def retrieve(self, request: AuthenticatedRequest, public_id: str) -> Response:
        item, context = monitoring.get_any_import(request.user, public_id)
        return Response(AdminImportDetailSerializer(item, context=context).data)

    @action(detail=False, methods=['get'])
    def overview(self, request: AuthenticatedRequest) -> Response:
        return Response(monitoring.get_overview())


class AdminAuditEventViewSet(ViewSet):
    permission_classes = [IsAuthenticated, CanViewImportAudit]

    def list(self, request: AuthenticatedRequest) -> Response:
        return paged_response(request, monitoring.list_audit_events(), AuditTrailSerializer)
