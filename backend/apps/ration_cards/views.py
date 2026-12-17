from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import scope_queryset_for_user

from .models import RationCard, RationCardCategory
from .serializers import (
    DigitalRationCardSerializer,
    RationCardCategorySerializer,
    RationCardSerializer,
)
from .services import renew_ration_card, transition_ration_card_status


class RationCardCategoryViewSet(viewsets.ModelViewSet):
    queryset = RationCardCategory.objects.select_related("state").all()
    serializer_class = RationCardCategorySerializer
    filterset_fields = ["is_active", "state"]
    search_fields = ["code", "name"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN", "STATE_ADMIN", perm_code="ration_cards.manage"
            )
        ]


class RationCardViewSet(viewsets.ModelViewSet):
    queryset = RationCard.objects.select_related(
        "household",
        "household__state",
        "household__district",
        "household__mandal",
        "category",
    ).prefetch_related("history", "household__members")
    serializer_class = RationCardSerializer
    filterset_fields = [
        "status",
        "category",
        "household__district",
        "household__mandal",
    ]
    search_fields = ["card_number", "household__head_name", "household__household_code"]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role_code == "BENEFICIARY":
            return qs.filter(household__beneficiary__user=user)
        return scope_queryset_for_user(
            qs,
            user,
            state_field="household__state",
            district_field="household__district",
            mandal_field="household__mandal",
        )

    def get_permissions(self):
        if self.action in ("list", "retrieve", "digital_card"):
            return [permissions.IsAuthenticated()]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "STATE_ADMIN",
                "DISTRICT_OFFICER",
                "MANDAL_OFFICER",
                perm_code="ration_cards.manage",
            )
        ]

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        card = self.get_object()
        updated = transition_ration_card_status(
            card,
            new_status="ACTIVE",
            actor=request.user,
            remarks=request.data.get("remarks", "Approved and activated"),
        )
        return Response(RationCardSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        card = self.get_object()
        updated = transition_ration_card_status(
            card,
            new_status="REJECTED",
            actor=request.user,
            remarks=request.data.get("remarks", "Rejected"),
        )
        return Response(RationCardSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def suspend(self, request, pk=None):
        card = self.get_object()
        updated = transition_ration_card_status(
            card,
            new_status="SUSPENDED",
            actor=request.user,
            remarks=request.data.get("remarks", "Suspended"),
        )
        return Response(RationCardSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def renew(self, request, pk=None):
        card = self.get_object()
        years = int(request.data.get("years", 5))
        updated = renew_ration_card(card, actor=request.user, years=years)
        return Response(RationCardSerializer(updated).data)

    @action(detail=True, methods=["get"], url_path="digital-card")
    def digital_card(self, request, pk=None):
        card = self.get_object()
        return Response(
            DigitalRationCardSerializer(card).data, status=status.HTTP_200_OK
        )
