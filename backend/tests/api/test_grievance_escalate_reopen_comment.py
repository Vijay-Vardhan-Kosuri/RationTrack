import pytest
from rest_framework import status

@pytest.mark.django_db
def test_grievance_escalate_comment_and_reopen(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["ben1"])
    g = api_client.post("/api/v1/grievances/records/", {
        "category": "OTHER", "priority": "LOW", "subject": "Delay", "description": "Queue too long"
    }).data
    assert api_client.post(f"/api/v1/grievances/records/{g['id']}/add-comment/", {"comment": "Please check"}).status_code == status.HTTP_200_OK
    api_client.force_authenticate(user=role_users["dso1"])
    assert api_client.post(f"/api/v1/grievances/records/{g['id']}/escalate/").status_code == status.HTTP_200_OK
    api_client.force_authenticate(user=role_users["ben1"])
    assert api_client.post(f"/api/v1/grievances/records/{g['id']}/reopen/").status_code == status.HTTP_200_OK
