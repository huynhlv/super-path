from rest_framework.routers import SimpleRouter

from .views.accounts import MemberAccountViewSet
from .views.transactions import TransactionViewSet

router = SimpleRouter(use_regex_path=False)
router.register('', MemberAccountViewSet, basename='member')
router.register('transactions', TransactionViewSet, basename='transaction')

urlpatterns = router.urls
