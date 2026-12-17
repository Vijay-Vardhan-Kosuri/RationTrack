from decimal import Decimal
import pytest
from apps.allocations.models import StockRequest
from apps.allocations.services import reject_or_cancel_stock_request
from apps.common.exceptions import BusinessRuleViolation

@pytest.mark.django_db
def test_cancel_pending_stock_request(role_users, core_pds_data):
    req = StockRequest.objects.create(
        request_number="REQ-U-1", warehouse=core_pds_data["wh1"], shop=core_pds_data["shop1"],
        commodity=core_pds_data["rice"], requested_quantity=Decimal("10.000"), requested_by=role_users["dealer1"],
    )
    updated = reject_or_cancel_stock_request(req, actor=role_users["dealer1"], new_status="CANCELLED")
    assert updated.status == "CANCELLED"
    with pytest.raises(BusinessRuleViolation):
        reject_or_cancel_stock_request(updated, actor=role_users["dealer1"], new_status="REJECTED")
