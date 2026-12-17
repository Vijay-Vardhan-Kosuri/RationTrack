import pytest
from rest_framework import status

@pytest.mark.django_db
def test_beneficiaries_list_and_approve(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["su"])
    res = api_client.get("/api/v1/beneficiaries/records/")
    assert res.status_code == status.HTTP_200_OK
    ben2 = core_pds_data["ben2"]
    app = api_client.post(f"/api/v1/beneficiaries/records/{ben2.id}/approve/")
    assert app.status_code == status.HTTP_200_OK
    assert app.data["approval_status"] == "APPROVED"
