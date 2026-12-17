from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import scope_queryset_for_user
from apps.commodities.models import Commodity, CommodityBatch
from apps.warehouses.models import Warehouse

from .models import ShopInventory, StockMovement, WarehouseInventory
from .serializers import (
    IncomingStockSerializer,
    ShopInventorySerializer,
    StockMovementSerializer,
    WarehouseInventorySerializer,
)
from .services import record_warehouse_incoming


class WarehouseInventoryViewSet(viewsets.ModelViewSet):
    queryset = WarehouseInventory.objects.select_related(
        "warehouse", "commodity", "batch"
    ).all()
    serializer_class = WarehouseInventorySerializer
    filterset_fields = ["warehouse", "commodity", "warehouse__district"]
    search_fields = ["warehouse__name", "warehouse__code", "commodity__name"]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role_code == "WAREHOUSE_MANAGER":
            return qs.filter(warehouse__manager=user)
        return scope_queryset_for_user(
            qs,
            user,
            state_field="warehouse__state",
            district_field="warehouse__district",
            mandal_field="warehouse__district",
        )

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "STATE_ADMIN",
                "DISTRICT_OFFICER",
                "WAREHOUSE_MANAGER",
                perm_code="warehouses.manage",
            )
        ]

    @action(detail=False, methods=["post"], url_path="record-incoming")
    def record_incoming(self, request):
        serializer = IncomingStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        warehouse = Warehouse.objects.get(pk=data["warehouse"])
        commodity = Commodity.objects.get(pk=data["commodity"])
        batch = (
            CommodityBatch.objects.filter(pk=data.get("batch")).first()
            if data.get("batch")
            else None
        )
        inv = record_warehouse_incoming(
            warehouse=warehouse,
            commodity=commodity,
            quantity=data["quantity"],
            batch=batch,
            actor=request.user,
            notes=data.get("notes", ""),
        )
        return Response(
            WarehouseInventorySerializer(inv).data, status=status.HTTP_201_CREATED
        )


class ShopInventoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ShopInventory.objects.select_related("shop", "commodity").all()
    serializer_class = ShopInventorySerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["shop", "commodity", "shop__district", "shop__mandal"]
    search_fields = ["shop__shop_code", "shop__name", "commodity__name"]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role_code == "SHOP_DEALER":
            return qs.filter(shop__dealer=user)
        if user.role_code == "BENEFICIARY":
            return qs.filter(shop__beneficiaries__user=user).distinct()
        return scope_queryset_for_user(
            qs,
            user,
            state_field="shop__state",
            district_field="shop__district",
            mandal_field="shop__mandal",
        )


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockMovement.objects.select_related(
        "warehouse", "shop", "commodity", "actor"
    ).all()
    serializer_class = StockMovementSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["movement_type", "warehouse", "shop", "commodity"]
    search_fields = ["reference_number", "notes", "commodity__name"]
