from django.urls import path

from .views.imports import (
    ImportConfirmView,
    ImportDetailView,
    ImportDiscardView,
    ImportListView,
    ImportRetryView,
    ImportReviewView,
)

urlpatterns = [
    path('', ImportListView.as_view(), name='import_list'),
    path('<str:public_id>/', ImportDetailView.as_view(), name='import_detail'),
    path('<str:public_id>/review/', ImportReviewView.as_view(), name='import_review'),
    path('<str:public_id>/confirm/', ImportConfirmView.as_view(), name='import_confirm'),
    path('<str:public_id>/retry/', ImportRetryView.as_view(), name='import_retry'),
    path('<str:public_id>/discard/', ImportDiscardView.as_view(), name='import_discard'),
]
