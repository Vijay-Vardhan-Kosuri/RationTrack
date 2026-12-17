from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ShopInventoryViewSet, StockMovementViewSet, WarehouseInventoryViewSet

router = DefaultRouter()
router.register(
    "warehouse-stock", WarehouseInventoryViewSet, basename="warehouse-inventory"
)
router.register("shop-stock", ShopInventoryViewSet, basename="shop-inventory")
router.register("movements", StockMovementViewSet, basename="stock-movement")

urlpatterns = [
    path("", include(router.urls)),
]
