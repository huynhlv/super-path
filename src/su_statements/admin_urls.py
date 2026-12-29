from django.urls import path

from .views.monitoring import (
    AdminAuditView,
    AdminImportDetailView,
    AdminImportListView,
    AdminOverviewView,
)

urlpatterns = [
    path('overview/', AdminOverviewView.as_view(), name='admin_overview'),
    path('imports/', AdminImportListView.as_view(), name='admin_import_list'),
    path('imports/<str:public_id>/', AdminImportDetailView.as_view(), name='admin_import_detail'),
    path('audit-events/', AdminAuditView.as_view(), name='admin_audit'),
]
