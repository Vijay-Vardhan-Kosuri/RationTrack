import pytest

@pytest.mark.django_db
def test_warehouse_manager_sees_only_assigned_warehouse(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["wh1"])
    res = api_client.get("/api/v1/warehouses/warehouses/")
    assert res.data["count"] == 1
    assert res.data["results"][0]["code"] == "WH-01"
