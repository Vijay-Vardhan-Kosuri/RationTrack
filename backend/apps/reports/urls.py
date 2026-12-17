from django.urls import path

from .views import DashboardSummaryView, ExportDistributionReportView

urlpatterns = [
    path("dashboard/", DashboardSummaryView.as_view(), name="dashboard-summary"),
    path(
        "export/distributions/",
        ExportDistributionReportView.as_view(),
        name="export-distributions",
    ),
]
