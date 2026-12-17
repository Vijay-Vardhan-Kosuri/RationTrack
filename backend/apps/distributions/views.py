from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import scope_queryset_for_user
from apps.beneficiaries.models import Beneficiary
from apps.entitlements.models import MonthlyEntitlement

from .models import Distribution
from .serializers import DistributionCreateSerializer, DistributionSerializer
from .services import cancel_distribution, create_ration_distribution


class DistributionViewSet(viewsets.ModelViewSet):
    queryset = (
        Distribution.objects.select_related(
            "shop", "beneficiary", "entitlement", "dealer"
        )
        .prefetch_related("items", "items__commodity")
        .all()
    )
    serializer_class = DistributionSerializer
    http_method_names = ["get", "post", "head", "options"]
    filterset_fields = ["status", "shop", "beneficiary", "entitlement__period_month"]
    search_fields = [
        "transaction_reference",
        "beneficiary__beneficiary_code",
        "beneficiary__full_name",
        "shop__shop_code",
    ]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role_code == "BENEFICIARY":
            return qs.filter(beneficiary__user=user)
        if user.role_code == "SHOP_DEALER":
            return qs.filter(shop__dealer=user)
        return scope_queryset_for_user(
            qs,
            user,
            state_field="shop__state",
            district_field="shop__district",
            mandal_field="shop__mandal",
        )

    def get_permissions(self):
        if self.action in ("list", "retrieve", "receipt"):
            return [permissions.IsAuthenticated()]
        if self.action == "cancel":
            return [
                HasRoleOrPermission("SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER")
            ]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN", "SHOP_DEALER", perm_code="distributions.create"
            )
        ]

    def create(self, request, *args, **kwargs):
        serializer = DistributionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        beneficiary = Beneficiary.objects.select_related(
            "household", "household__ration_card", "assigned_shop"
        ).get(pk=data["beneficiary"])
        entitlement = MonthlyEntitlement.objects.get(pk=data["entitlement"])
        dist = create_ration_distribution(
            beneficiary=beneficiary,
            entitlement=entitlement,
            items_payload=data["items"],
            dealer_user=request.user,
            idempotency_key=data.get("idempotency_key") or None,
            beneficiary_confirmed=data.get("beneficiary_confirmed", True),
        )
        return Response(
            DistributionSerializer(dist).data, status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        dist = self.get_object()
        reason = request.data.get("reason", "Cancelled by authorized officer")
        updated = cancel_distribution(dist, actor=request.user, reason=reason)
        return Response(DistributionSerializer(updated).data)

    @action(detail=True, methods=["get"])
    def receipt(self, request, pk=None):
        dist = self.get_object()
        return Response(
            {
                "receipt_title": "RationTrack PDS Official Distribution Receipt",
                "distribution": DistributionSerializer(dist).data,
            }
        )
