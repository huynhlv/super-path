from django.urls import path

from .views.accounts import MemberAccountView
from .views.transactions import TransactionListView


urlpatterns = [
    path('account/', MemberAccountView.as_view(), name='member_account'),
    path('transactions/', TransactionListView.as_view(), name='member_transactions'),
]
