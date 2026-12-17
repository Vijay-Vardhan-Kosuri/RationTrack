import pytest
from rest_framework import status

@pytest.mark.django_db
def test_transactions_ledger_list_and_filter(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["su"])
    res = api_client.get("/api/v1/transactions/ledger/?transaction_type=STOCK_RECEIVED")
    assert res.status_code == status.HTTP_200_OK
    assert res.data["count"] >= 2
