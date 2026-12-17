from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    EntitlementRuleViewSet,
    EntitlementSchemeViewSet,
    MonthlyEntitlementViewSet,
)

router = DefaultRouter()
router.register("schemes", EntitlementSchemeViewSet, basename="entitlement-scheme")
router.register("rules", EntitlementRuleViewSet, basename="entitlement-rule")
router.register("monthly", MonthlyEntitlementViewSet, basename="monthly-entitlement")

urlpatterns = [
    path("", include(router.urls)),
]
