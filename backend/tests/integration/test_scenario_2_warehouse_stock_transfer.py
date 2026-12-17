import pytest
from rest_framework import status

@pytest.mark.django_db
def test_scenario_2_warehouse_to_shop_transfer(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["wh1"])
    inc = api_client.post("/api/v1/inventory/warehouse-stock/record-incoming/", {
        "warehouse": core_pds_data["wh1"].id, "commodity": core_pds_data["rice"].id, "quantity": "500.000",
    })
    assert inc.status_code == status.HTTP_201_CREATED

    api_client.force_authenticate(user=role_users["dealer1"])
    req = api_client.post("/api/v1/allocations/requests/", {
        "warehouse": core_pds_data["wh1"].id, "shop": core_pds_data["shop1"].id,
        "commodity": core_pds_data["rice"].id, "requested_quantity": "300.000",
    }).data
    api_client.force_authenticate(user=role_users["dso1"])
    api_client.post(f"/api/v1/allocations/requests/{req['id']}/approve/")
    api_client.force_authenticate(user=role_users["wh1"])
    api_client.post(f"/api/v1/allocations/requests/{req['id']}/dispatch/")
    api_client.force_authenticate(user=role_users["dealer1"])
    rcv = api_client.post(f"/api/v1/allocations/requests/{req['id']}/confirm-receipt/")
    assert rcv.data["status"] == "RECEIVED"
