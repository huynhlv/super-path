from typing import Any

from django.core.paginator import Page
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from sucore.requests import AuthenticatedRequest

from . import admin_services
from .admin_serializers import (
    AdminImportDetailSerializer,
    AdminImportSerializer,
    AuditTrailSerializer,
)


def page_response(page: Page[Any], results: Any) -> Response:
    return Response({
        'count': page.paginator.count,
        'page': page.number,
        'pages': page.paginator.num_pages,
        'results': results,
    })


class AdminOverviewView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request: AuthenticatedRequest) -> Response:
        return Response(admin_services.get_overview(request.user))


class AdminImportListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request: AuthenticatedRequest) -> Response:
        page = admin_services.list_all_imports(
            request.user,
            view=request.query_params.get('view', 'all'),
            page=request.query_params.get('page'),
        )
        return page_response(page, AdminImportSerializer(list(page), many=True).data)


class AdminImportDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request: AuthenticatedRequest, public_id: str) -> Response:
        item, context = admin_services.get_any_import(request.user, public_id)
        return Response(AdminImportDetailSerializer(item, context=context).data)


class AdminAuditView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request: AuthenticatedRequest) -> Response:
        page = admin_services.list_audit_events(
            request.user, page=request.query_params.get('page'))
        return page_response(page, AuditTrailSerializer(list(page), many=True).data)
