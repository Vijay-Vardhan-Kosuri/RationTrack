from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import StockRequestViewSet

router = DefaultRouter()
router.register("requests", StockRequestViewSet, basename="stock-request")

urlpatterns = [
    path("", include(router.urls)),
]
