from rest_framework.routers import SimpleRouter

from .views.monitoring import AdminAuditEventViewSet, AdminImportViewSet

router = SimpleRouter(use_regex_path=False)
router.register('imports', AdminImportViewSet, basename='admin-import')
router.register('audit-events', AdminAuditEventViewSet, basename='admin-audit-event')

urlpatterns = router.urls
