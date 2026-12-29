from rest_framework.routers import SimpleRouter

from .views.imports import ImportViewSet

router = SimpleRouter(use_regex_path=False)
router.register('', ImportViewSet, basename='import')

urlpatterns = router.urls
