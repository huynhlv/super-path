from typing import Any

from django.core.paginator import Page
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from su_statements.permissions import CanMonitorImports, CanViewImportAudit
from su_statements.serializers.monitoring import (
    AdminImportDetailSerializer,
    AdminImportSerializer,
    AuditTrailSerializer,
)
from su_statements.services import monitoring
from sucore.requests import AuthenticatedRequest


def page_response(page: Page[Any], results: Any) -> Response:
    return Response({
        'count': page.paginator.count,
        'page': page.number,
        'pages': page.paginator.num_pages,
        'results': results,
    })


class AdminOverviewView(APIView):
    permission_classes = [IsAuthenticated, CanMonitorImports]

    def get(self, request: AuthenticatedRequest) -> Response:
        return Response(monitoring.get_overview())


class AdminImportListView(APIView):
    permission_classes = [IsAuthenticated, CanMonitorImports]

    def get(self, request: AuthenticatedRequest) -> Response:
        page = monitoring.list_all_imports(
            view=request.query_params.get('view', 'all'),
            page=request.query_params.get('page'),
        )
        return page_response(page, AdminImportSerializer(list(page), many=True).data)


class AdminImportDetailView(APIView):
    permission_classes = [IsAuthenticated, CanMonitorImports]

    def get(self, request: AuthenticatedRequest, public_id: str) -> Response:
        item, context = monitoring.get_any_import(request.user, public_id)
        return Response(AdminImportDetailSerializer(item, context=context).data)


class AdminAuditView(APIView):
    permission_classes = [IsAuthenticated, CanViewImportAudit]

    def get(self, request: AuthenticatedRequest) -> Response:
        page = monitoring.list_audit_events(page=request.query_params.get('page'))
        return page_response(page, AuditTrailSerializer(list(page), many=True).data)
