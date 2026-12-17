import pytest
from rest_framework import status

@pytest.mark.django_db
def test_scenario_5_beneficiary_grievance_resolution(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["ben1"])
    grv = api_client.post("/api/v1/grievances/records/", {
        "category": "QUALITY_ISSUE", "priority": "HIGH", "subject": "Moisture in rice", "description": "Bag was damp"
    }).data
    api_client.force_authenticate(user=role_users["dso1"])
    res = api_client.post(f"/api/v1/grievances/records/{grv['id']}/update-status/", {"status": "RESOLVED", "notes": "Replaced stock"})
    assert res.data["status"] == "RESOLVED"
    api_client.force_authenticate(user=role_users["ben1"])
    track = api_client.get(f"/api/v1/grievances/records/{grv['id']}/")
    assert track.data["status"] == "RESOLVED"
