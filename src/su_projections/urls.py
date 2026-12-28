from django.urls import path

from .views import ProjectionView

urlpatterns = [
    path('', ProjectionView.as_view(), name='projections'),
]
