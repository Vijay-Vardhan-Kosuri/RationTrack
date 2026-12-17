from rest_framework import permissions, viewsets

from apps.authorization.permissions import HasRoleOrPermission

from .models import Commodity, CommodityBatch, CommodityPricing
from .serializers import (
    CommodityBatchSerializer,
    CommodityPricingSerializer,
    CommoditySerializer,
)


class CommodityViewSet(viewsets.ModelViewSet):
    queryset = Commodity.objects.prefetch_related("pricings").all()
    serializer_class = CommoditySerializer
    filterset_fields = ["category", "unit", "is_active"]
    search_fields = ["code", "name", "category"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN", "STATE_ADMIN", perm_code="commodities.manage"
            )
        ]


class CommodityPricingViewSet(viewsets.ModelViewSet):
    queryset = CommodityPricing.objects.select_related("commodity", "state").all()
    serializer_class = CommodityPricingSerializer
    filterset_fields = ["commodity", "state", "card_category_code", "is_active"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN", "STATE_ADMIN", perm_code="commodities.manage"
            )
        ]


class CommodityBatchViewSet(viewsets.ModelViewSet):
    queryset = CommodityBatch.objects.select_related("commodity").all()
    serializer_class = CommodityBatchSerializer
    filterset_fields = ["commodity", "quality_grade"]
    search_fields = ["batch_number", "supplier_name", "commodity__name"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "STATE_ADMIN",
                "WAREHOUSE_MANAGER",
                perm_code="warehouses.manage",
            )
        ]
