import pytest
from rest_framework import status

@pytest.mark.django_db
def test_stock_movements_endpoint(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["wh1"])
    res = api_client.get("/api/v1/inventory/movements/")
    assert res.status_code == status.HTTP_200_OK
    assert res.data["count"] >= 2
