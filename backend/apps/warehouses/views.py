from rest_framework import permissions, viewsets

from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import scope_queryset_for_user

from .models import Warehouse
from .serializers import WarehouseSerializer


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.select_related("state", "district", "manager").all()
    serializer_class = WarehouseSerializer
    filterset_fields = ["state", "district", "is_active", "manager"]
    search_fields = ["code", "name", "address"]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role_code == "WAREHOUSE_MANAGER":
            return qs.filter(manager=user)
        return scope_queryset_for_user(qs, user, mandal_field="district")

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "STATE_ADMIN",
                "DISTRICT_OFFICER",
                perm_code="warehouses.manage",
            )
        ]
