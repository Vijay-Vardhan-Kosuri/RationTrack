import pytest
from rest_framework import status

@pytest.mark.django_db
def test_commodities_crud(api_client, role_users):
    api_client.force_authenticate(user=role_users["sa"])
    res = api_client.post("/api/v1/commodities/items/", {
        "code": "KERO", "name": "Kerosene", "category": "FUEL", "unit": "LITRE", "base_price_per_unit": "32.00"
    })
    assert res.status_code == status.HTTP_201_CREATED
    lst = api_client.get("/api/v1/commodities/items/")
    assert lst.status_code == status.HTTP_200_OK
