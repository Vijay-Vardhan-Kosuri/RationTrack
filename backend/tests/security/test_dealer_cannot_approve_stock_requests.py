from decimal import Decimal
import pytest
from rest_framework import status
from apps.allocations.models import StockRequest

@pytest.mark.django_db
def test_dealer_cannot_approve_own_stock_request(api_client, role_users, core_pds_data):
    req = StockRequest.objects.create(
        request_number="REQ-SEC-1", warehouse=core_pds_data["wh1"], shop=core_pds_data["shop1"],
        commodity=core_pds_data["rice"], requested_quantity=Decimal("10.000"), requested_by=role_users["dealer1"],
    )
    api_client.force_authenticate(user=role_users["dealer1"])
    assert api_client.post(f"/api/v1/allocations/requests/{req.id}/approve/").status_code == status.HTTP_403_FORBIDDEN
