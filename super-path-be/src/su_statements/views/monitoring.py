from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from su_statements.constants.monitoring import VIEWS
from su_statements.permissions import CanMonitorImports, CanViewImportAudit
from su_statements.serializers.monitoring import (
    AdminImportDetailSerializer,
    AdminImportSerializer,
    AuditTrailSerializer,
    OverviewSerializer,
)
from su_statements.services import monitoring
from sucore.pagination import CURSOR_PARAMETER, page_schema, paged_response
from sucore.requests import AuthenticatedRequest


class AdminImportViewSet(ViewSet):
    permission_classes = [IsAuthenticated, CanMonitorImports]
    lookup_field = 'uuid'

    @extend_schema(
        parameters=[OpenApiParameter('view', str, enum=list(VIEWS)), CURSOR_PARAMETER],
        responses=page_schema(AdminImportSerializer),
    )
    def list(self, request: AuthenticatedRequest) -> Response:
        rows = monitoring.list_all_imports(view=request.query_params.get('view', 'all'))
        return paged_response(request, rows, AdminImportSerializer)

    @extend_schema(responses=AdminImportDetailSerializer)
    def retrieve(self, request: AuthenticatedRequest, uuid: str) -> Response:
        item, context = monitoring.get_any_import(request.user, uuid)
        return Response(AdminImportDetailSerializer(item, context=context).data)

    @extend_schema(responses=OverviewSerializer)
    @action(detail=False, methods=['get'])
    def overview(self, request: AuthenticatedRequest) -> Response:
        return Response(OverviewSerializer(monitoring.get_overview()).data)


class AdminAuditEventViewSet(ViewSet):
    permission_classes = [IsAuthenticated, CanViewImportAudit]

    @extend_schema(parameters=[CURSOR_PARAMETER], responses=page_schema(AuditTrailSerializer))
    def list(self, request: AuthenticatedRequest) -> Response:
        return paged_response(request, monitoring.list_audit_events(), AuditTrailSerializer)
