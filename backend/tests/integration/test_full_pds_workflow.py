from decimal import Decimal
import pytest
from apps.allocations.models import StockRequest
from apps.allocations.services import approve_stock_request, confirm_receipt, dispatch_stock_request
from apps.common.exceptions import BusinessRuleViolation, DuplicateOperationError, InsufficientStockError
from apps.distributions.services import cancel_distribution, create_ration_distribution
from apps.entitlements.models import MonthlyEntitlement
from apps.entitlements.services import generate_monthly_entitlements
from apps.inventory.models import ShopInventory, WarehouseInventory


@pytest.mark.django_db
def test_end_to_end_stock_allocation_entitlement_and_distribution(role_users, core_pds_data):
    wh1 = core_pds_data["wh1"]
    shop1 = core_pds_data["shop1"]
    rice = core_pds_data["rice"]
    ben1 = core_pds_data["ben1"]

    req = StockRequest.objects.create(
        request_number="REQ-E2E-001",
        warehouse=wh1,
        shop=shop1,
        commodity=rice,
        requested_quantity=Decimal("200.000"),
        requested_by=role_users["dealer1"],
    )
    approve_stock_request(req, actor=role_users["dso1"], approved_quantity=Decimal("200.000"))
    dispatch_stock_request(req, actor=role_users["wh1"], vehicle_number="TS-09-TEST")
    confirm_receipt(req, actor=role_users["dealer1"])

    wh_inv = WarehouseInventory.objects.get(warehouse=wh1, commodity=rice)
    shop_inv = ShopInventory.objects.get(shop=shop1, commodity=rice)
    assert wh_inv.quantity_available == Decimal("4800.000")
    assert shop_inv.quantity_available == Decimal("200.000")

    gen = generate_monthly_entitlements(period_month="2026-12", actor=role_users["dso1"])
    assert gen["created"] >= 1

    ent = MonthlyEntitlement.objects.get(beneficiary=ben1, period_month="2026-12")
    dist = create_ration_distribution(
        beneficiary=ben1,
        entitlement=ent,
        items_payload=[{"commodity": rice.id, "quantity": "6.000"}],
        dealer_user=role_users["dealer1"],
        idempotency_key="idem-e2e-1",
    )
    assert dist.status == "COMPLETED"
    shop_inv.refresh_from_db()
    assert shop_inv.quantity_available == Decimal("194.000")

    # Duplicate idempotency key must fail
    with pytest.raises(DuplicateOperationError):
        create_ration_distribution(
            beneficiary=ben1,
            entitlement=ent,
            items_payload=[{"commodity": rice.id, "quantity": "1.000"}],
            dealer_user=role_users["dealer1"],
            idempotency_key="idem-e2e-1",
        )

    # Exceeding remaining entitlement (4 KG left) must fail
    with pytest.raises(BusinessRuleViolation):
        create_ration_distribution(
            beneficiary=ben1,
            entitlement=ent,
            items_payload=[{"commodity": rice.id, "quantity": "5.000"}],
            dealer_user=role_users["dealer1"],
            idempotency_key="idem-e2e-2",
        )

    # Reversal restores shop inventory
    cancel_distribution(dist, actor=role_users["dso1"], reason="Test reversal")
    shop_inv.refresh_from_db()
    assert shop_inv.quantity_available == Decimal("200.000")
