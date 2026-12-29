from django.urls import path

from .views.projections import ProjectionView

urlpatterns = [
    path('', ProjectionView.as_view(), name='projections'),
]
