from django.urls import path

from .views import MemberAccountView, TransactionListView


urlpatterns = [
    path('account/', MemberAccountView.as_view(), name='member_account'),
    path('transactions/', TransactionListView.as_view(), name='member_transactions'),
]
