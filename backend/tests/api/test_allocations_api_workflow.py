import pytest
from rest_framework import status

@pytest.mark.django_db
def test_stock_allocation_full_api_flow(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["dealer1"])
    req = api_client.post("/api/v1/allocations/requests/", {
        "warehouse": core_pds_data["wh1"].id, "shop": core_pds_data["shop1"].id,
        "commodity": core_pds_data["rice"].id, "requested_quantity": "100.000",
    })
    assert req.status_code == status.HTTP_201_CREATED
    rid = req.data["id"]

    api_client.force_authenticate(user=role_users["dso1"])
    assert api_client.post(f"/api/v1/allocations/requests/{rid}/approve/").status_code == status.HTTP_200_OK

    api_client.force_authenticate(user=role_users["wh1"])
    assert api_client.post(f"/api/v1/allocations/requests/{rid}/dispatch/", {"vehicle_number": "TS-01"}).status_code == status.HTTP_200_OK

    api_client.force_authenticate(user=role_users["dealer1"])
    rcv = api_client.post(f"/api/v1/allocations/requests/{rid}/confirm-receipt/")
    assert rcv.status_code == status.HTTP_200_OK
    assert rcv.data["status"] == "RECEIVED"
