import pytest
from rest_framework import status

@pytest.mark.django_db
def test_record_warehouse_incoming_api(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["wh1"])
    res = api_client.post("/api/v1/inventory/warehouse-stock/record-incoming/", {
        "warehouse": core_pds_data["wh1"].id, "commodity": core_pds_data["rice"].id, "quantity": "250.000", "notes": "API test"
    })
    assert res.status_code == status.HTTP_201_CREATED
    assert float(res.data["quantity_available"]) == 5250.0
