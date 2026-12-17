import pytest
from rest_framework import status

@pytest.mark.django_db
def test_grievance_lifecycle_api(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["ben1"])
    sub = api_client.post("/api/v1/grievances/records/", {
        "category": "SHORT_WEIGHT", "priority": "HIGH", "subject": "Less rice", "description": "Received 1kg less"
    })
    assert sub.status_code == status.HTTP_201_CREATED
    gid = sub.data["id"]

    api_client.force_authenticate(user=role_users["mso1"])
    upd = api_client.post(f"/api/v1/grievances/records/{gid}/update-status/", {"status": "RESOLVED", "notes": "Compensated"})
    assert upd.status_code == status.HTTP_200_OK
    assert upd.data["status"] == "RESOLVED"
