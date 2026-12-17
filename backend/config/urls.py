from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from apps.common.views import HealthCheckView, ReadinessCheckView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", HealthCheckView.as_view(), name="health-check"),
    path("ready/", ReadinessCheckView.as_view(), name="readiness-check"),
    # OpenAPI & Swagger
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    # API v1
    path("api/v1/auth/", include("apps.authentication.urls")),
    path("api/v1/accounts/", include("apps.accounts.urls")),
    path("api/v1/rbac/", include("apps.authorization.urls")),
    path("api/v1/locations/", include("apps.common.urls")),
    path("api/v1/households/", include("apps.households.urls")),
    path("api/v1/beneficiaries/", include("apps.beneficiaries.urls")),
    path("api/v1/ration-cards/", include("apps.ration_cards.urls")),
    path("api/v1/commodities/", include("apps.commodities.urls")),
    path("api/v1/warehouses/", include("apps.warehouses.urls")),
    path("api/v1/shops/", include("apps.ration_shops.urls")),
    path("api/v1/inventory/", include("apps.inventory.urls")),
    path("api/v1/allocations/", include("apps.allocations.urls")),
    path("api/v1/entitlements/", include("apps.entitlements.urls")),
    path("api/v1/distributions/", include("apps.distributions.urls")),
    path("api/v1/transactions/", include("apps.transactions.urls")),
    path("api/v1/grievances/", include("apps.grievances.urls")),
    path("api/v1/inspections/", include("apps.inspections.urls")),
    path("api/v1/notifications/", include("apps.notifications.urls")),
    path("api/v1/reports/", include("apps.reports.urls")),
    path("api/v1/audit/", include("apps.audit.urls")),
]
