import pytest
from rest_framework import status

@pytest.mark.django_db
def test_ration_card_approve_renew_suspend_digital(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["su"])
    c2 = core_pds_data["card2"]
    assert api_client.post(f"/api/v1/ration-cards/cards/{c2.id}/approve/").status_code == status.HTTP_200_OK
    assert api_client.post(f"/api/v1/ration-cards/cards/{c2.id}/renew/").status_code == status.HTTP_200_OK
    dig = api_client.get(f"/api/v1/ration-cards/cards/{c2.id}/digital-card/")
    assert dig.status_code == status.HTTP_200_OK
    assert dig.data["card_number"] == "RC-002"
    assert api_client.post(f"/api/v1/ration-cards/cards/{c2.id}/suspend/").status_code == status.HTTP_200_OK
