from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import scope_queryset_for_user

from .models import EntitlementRule, EntitlementScheme, MonthlyEntitlement
from .serializers import (
    EntitlementRuleSerializer,
    EntitlementSchemeSerializer,
    MonthlyEntitlementSerializer,
)
from .services import generate_monthly_entitlements


class EntitlementSchemeViewSet(viewsets.ModelViewSet):
    queryset = (
        EntitlementScheme.objects.select_related("card_category", "state")
        .prefetch_related("rules")
        .all()
    )
    serializer_class = EntitlementSchemeSerializer
    filterset_fields = ["card_category", "state", "is_active"]
    search_fields = ["code", "name"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [HasRoleOrPermission("SUPER_ADMIN", "STATE_ADMIN")]


class EntitlementRuleViewSet(viewsets.ModelViewSet):
    queryset = EntitlementRule.objects.select_related("scheme", "commodity").all()
    serializer_class = EntitlementRuleSerializer
    filterset_fields = ["scheme", "commodity", "is_active"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [HasRoleOrPermission("SUPER_ADMIN", "STATE_ADMIN")]


class MonthlyEntitlementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = (
        MonthlyEntitlement.objects.select_related(
            "beneficiary", "beneficiary__assigned_shop", "scheme"
        )
        .prefetch_related("items", "items__commodity")
        .all()
    )
    serializer_class = MonthlyEntitlementSerializer
    filterset_fields = ["period_month", "status", "beneficiary"]
    search_fields = [
        "beneficiary__beneficiary_code",
        "beneficiary__full_name",
        "period_month",
    ]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role_code == "BENEFICIARY":
            return qs.filter(beneficiary__user=user)
        if user.role_code == "SHOP_DEALER":
            return qs.filter(beneficiary__assigned_shop__dealer=user)
        return scope_queryset_for_user(
            qs,
            user,
            state_field="beneficiary__state",
            district_field="beneficiary__district",
            mandal_field="beneficiary__mandal",
        )

    @action(
        detail=False,
        methods=["post"],
        url_path="generate",
        permission_classes=[
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "STATE_ADMIN",
                "DISTRICT_OFFICER",
                perm_code="entitlements.generate",
            )
        ],
    )
    def generate(self, request):
        period_month = request.data.get("period_month")
        district_id = request.data.get("district_id")
        if not period_month:
            return Response(
                {"detail": "period_month (YYYY-MM) is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        result = generate_monthly_entitlements(
            period_month=period_month,
            actor=request.user,
            district_id=int(district_id) if district_id else None,
        )
        return Response(result, status=status.HTTP_201_CREATED)
