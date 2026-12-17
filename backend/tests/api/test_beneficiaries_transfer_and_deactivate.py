import pytest
from rest_framework import status

@pytest.mark.django_db
def test_beneficiary_transfer_and_deactivate(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["su"])
    ben1 = core_pds_data["ben1"]
    trf = api_client.post(f"/api/v1/beneficiaries/records/{ben1.id}/transfer-shop/", {"shop_id": core_pds_data["shop2"].id})
    assert trf.status_code == status.HTTP_200_OK
    deact = api_client.post(f"/api/v1/beneficiaries/records/{ben1.id}/deactivate/")
    assert deact.status_code == status.HTTP_200_OK
    assert deact.data["approval_status"] == "DEACTIVATED"
