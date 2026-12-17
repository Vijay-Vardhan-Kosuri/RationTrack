from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CommodityBatchViewSet, CommodityPricingViewSet, CommodityViewSet

router = DefaultRouter()
router.register("items", CommodityViewSet, basename="commodity")
router.register("pricing", CommodityPricingViewSet, basename="commodity-pricing")
router.register("batches", CommodityBatchViewSet, basename="commodity-batch")

urlpatterns = [
    path("", include(router.urls)),
]
