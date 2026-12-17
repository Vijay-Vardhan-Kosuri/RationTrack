import pytest
from rest_framework import status

@pytest.mark.django_db
def test_warehouses_list_and_create(api_client, role_users, geo_hierarchy):
    api_client.force_authenticate(user=role_users["sa"])
    res = api_client.post("/api/v1/warehouses/warehouses/", {
        "code": "WH-NEW", "name": "New Depot", "state": geo_hierarchy["state"].id,
        "district": geo_hierarchy["district1"].id, "address": "Depot Rd", "capacity_mt": "1000.000",
    })
    assert res.status_code == status.HTTP_201_CREATED
