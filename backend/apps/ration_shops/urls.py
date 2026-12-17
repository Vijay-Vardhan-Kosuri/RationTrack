from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import FairPriceShopViewSet

router = DefaultRouter()
router.register("shops", FairPriceShopViewSet, basename="fair-price-shop")

urlpatterns = [
    path("", include(router.urls)),
]
