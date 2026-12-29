from drf_spectacular.utils import extend_schema
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from su_accounts.permissions import CanViewAccount
from su_accounts.requests import MemberRequest
from su_projections.serializers.projections import (
    ComparisonSerializer,
    ProjectionSerializer,
    StartingPointSerializer,
)
from su_projections.services import projections


class ProjectionViewSet(ViewSet):
    permission_classes = [IsAuthenticated, CanViewAccount]

    @extend_schema(responses=StartingPointSerializer)
    @action(detail=False, methods=['get'], url_path='starting-point')
    def starting_point(self, request: MemberRequest) -> Response:
        """Suggest inputs from the member's account."""
        starting_point = projections.get_starting_point(request.member_account)
        return Response(StartingPointSerializer(starting_point).data)

    @extend_schema(request=ProjectionSerializer, responses=ComparisonSerializer)
    @action(detail=False, methods=['post'])
    def compare(self, request: MemberRequest) -> Response:
        """Calculate the scenarios. Nothing is saved."""
        serializer = ProjectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        member, scenarios = serializer.to_inputs()
        results = projections.compare_scenarios(member, scenarios)
        return Response(ComparisonSerializer({'scenarios': results}).data)
