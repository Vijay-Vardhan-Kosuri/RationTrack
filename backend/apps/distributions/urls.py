from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DistributionViewSet

router = DefaultRouter()
router.register("records", DistributionViewSet, basename="distribution")

urlpatterns = [
    path("", include(router.urls)),
]
