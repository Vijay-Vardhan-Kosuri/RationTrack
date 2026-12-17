import pytest
from rest_framework import status

@pytest.mark.django_db
def test_ration_card_categories_list(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["ben1"])
    res = api_client.get("/api/v1/ration-cards/categories/")
    assert res.status_code == status.HTTP_200_OK
    assert res.data["count"] == 2
