import pytest
from rest_framework import status

@pytest.mark.django_db
def test_scenario_7_audit_trail_and_report_export(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["su"])
    api_client.post(f"/api/v1/beneficiaries/records/{core_pds_data['ben2'].id}/approve/")
    audit = api_client.get("/api/v1/audit/logs/?action=BENEFICIARY_APPROVED")
    assert audit.status_code == status.HTTP_200_OK
    assert audit.data["count"] >= 1
    csv_res = api_client.get("/api/v1/reports/export/distributions/?export_format=csv")
    assert csv_res.status_code == status.HTTP_200_OK
