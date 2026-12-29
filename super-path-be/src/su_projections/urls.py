from rest_framework.routers import SimpleRouter

from .views.projections import ProjectionViewSet

router = SimpleRouter(use_regex_path=False)
router.register('', ProjectionViewSet, basename='projection')

urlpatterns = router.urls
