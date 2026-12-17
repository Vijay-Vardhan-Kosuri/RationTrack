from rest_framework import permissions, viewsets

from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import scope_queryset_for_user

from .models import FairPriceShop
from .serializers import FairPriceShopSerializer


class FairPriceShopViewSet(viewsets.ModelViewSet):
    queryset = FairPriceShop.objects.select_related(
        "state", "district", "mandal", "village", "dealer", "inspector"
    ).all()
    serializer_class = FairPriceShopSerializer
    filterset_fields = ["state", "district", "mandal", "village", "status", "dealer"]
    search_fields = ["shop_code", "name", "address"]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role_code == "SHOP_DEALER":
            return qs.filter(dealer=user)
        if user.role_code == "PDS_INSPECTOR":
            return qs.filter(inspector=user) | scope_queryset_for_user(qs, user)
        if user.role_code == "BENEFICIARY":
            return qs.filter(beneficiaries__user=user).distinct()
        return scope_queryset_for_user(qs, user)

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "STATE_ADMIN",
                "DISTRICT_OFFICER",
                perm_code="shops.manage",
            )
        ]
