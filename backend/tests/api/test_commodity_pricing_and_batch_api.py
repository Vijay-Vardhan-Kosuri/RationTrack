import pytest
from rest_framework import status

@pytest.mark.django_db
def test_commodity_pricing_and_batches_list(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["sa"])
    assert api_client.get("/api/v1/commodities/pricing/").status_code == status.HTTP_200_OK
    assert api_client.get("/api/v1/commodities/batches/").status_code == status.HTTP_200_OK
