from dataclasses import asdict

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from su_accounts.permissions import CanViewAccount
from su_accounts.requests import MemberRequest
from su_projections.serializers.projections import ProjectionSerializer, StartingPointSerializer
from su_projections.services import projections


class ProjectionView(APIView):
    """GET suggests inputs from the member's account. POST calculates; nothing
    is saved."""

    permission_classes = [IsAuthenticated, CanViewAccount]

    def get(self, request: MemberRequest) -> Response:
        starting_point = projections.get_starting_point(request.member_account)
        return Response(StartingPointSerializer(starting_point).data)

    def post(self, request: MemberRequest) -> Response:
        serializer = ProjectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        member, scenarios = serializer.to_inputs()
        results = projections.compare_scenarios(member, scenarios)
        return Response({'scenarios': [asdict(result) for result in results]})
