from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    DistrictViewSet,
    MandalViewSet,
    StateViewSet,
    SystemConfigurationViewSet,
    VillageViewSet,
)

router = DefaultRouter()
router.register("states", StateViewSet, basename="state")
router.register("districts", DistrictViewSet, basename="district")
router.register("mandals", MandalViewSet, basename="mandal")
router.register("villages", VillageViewSet, basename="village")
router.register("configurations", SystemConfigurationViewSet, basename="configuration")

urlpatterns = [
    path("", include(router.urls)),
]
