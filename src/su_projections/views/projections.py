from dataclasses import asdict

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from su_projections.serializers.projections import ProjectionSerializer, StartingPointSerializer
from su_projections.services import projections
from sucore.requests import AuthenticatedRequest


class ProjectionView(APIView):
    """GET suggests inputs from the member's account. POST calculates; nothing
    is saved."""

    permission_classes = [IsAuthenticated]

    def get(self, request: AuthenticatedRequest) -> Response:
        return Response(StartingPointSerializer(projections.get_starting_point(request.user)).data)

    def post(self, request: AuthenticatedRequest) -> Response:
        serializer = ProjectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        member, scenarios = serializer.to_inputs()
        results = projections.compare_scenarios(request.user, member, scenarios)
        return Response({'scenarios': [asdict(result) for result in results]})
