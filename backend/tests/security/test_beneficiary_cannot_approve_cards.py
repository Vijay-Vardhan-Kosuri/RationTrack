import pytest
from rest_framework import status

@pytest.mark.django_db
def test_beneficiary_cannot_approve_ration_card(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["ben1"])
    res = api_client.post(f"/api/v1/ration-cards/cards/{core_pds_data['card2'].id}/approve/")
    assert res.status_code == status.HTTP_403_FORBIDDEN
