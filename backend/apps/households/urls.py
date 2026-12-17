from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import FamilyMemberViewSet, HouseholdViewSet

router = DefaultRouter()
router.register("households", HouseholdViewSet, basename="household")
router.register("members", FamilyMemberViewSet, basename="family-member")

urlpatterns = [
    path("", include(router.urls)),
]
