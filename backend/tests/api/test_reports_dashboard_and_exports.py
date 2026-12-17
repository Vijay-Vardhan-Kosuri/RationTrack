import pytest
from rest_framework import status

@pytest.mark.django_db
def test_dashboard_and_report_exports(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["su"])
    dash = api_client.get("/api/v1/reports/dashboard/")
    assert dash.status_code == status.HTTP_200_OK
    assert "kpis" in dash.data
    assert api_client.get("/api/v1/reports/export/distributions/?export_format=csv").status_code == status.HTTP_200_OK
    assert api_client.get("/api/v1/reports/export/distributions/?export_format=xlsx").status_code == status.HTTP_200_OK
    assert api_client.get("/api/v1/reports/export/distributions/?export_format=pdf").status_code == status.HTTP_200_OK
