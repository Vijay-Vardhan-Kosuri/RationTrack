import pytest
from rest_framework import status

@pytest.mark.django_db
def test_shops_list_and_create(api_client, role_users, geo_hierarchy):
    api_client.force_authenticate(user=role_users["dso1"])
    res = api_client.post("/api/v1/shops/shops/", {
        "shop_code": "FPS-99", "name": "Test FPS 99", "state": geo_hierarchy["state"].id,
        "district": geo_hierarchy["district1"].id, "mandal": geo_hierarchy["mandal1"].id,
        "village": geo_hierarchy["village1"].id, "address": "Main Rd",
    })
    assert res.status_code == status.HTTP_201_CREATED
