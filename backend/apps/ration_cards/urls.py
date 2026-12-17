from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import RationCardCategoryViewSet, RationCardViewSet

router = DefaultRouter()
router.register(
    "categories", RationCardCategoryViewSet, basename="ration-card-category"
)
router.register("cards", RationCardViewSet, basename="ration-card")

urlpatterns = [
    path("", include(router.urls)),
]
