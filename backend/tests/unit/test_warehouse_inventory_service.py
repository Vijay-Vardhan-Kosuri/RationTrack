from decimal import Decimal
import pytest
from apps.common.exceptions import BusinessRuleViolation, InsufficientStockError
from apps.inventory.services import deduct_warehouse_stock, record_warehouse_incoming

@pytest.mark.django_db
def test_warehouse_incoming_and_deduct(role_users, core_pds_data):
    wh = core_pds_data["wh1"]
    rice = core_pds_data["rice"]
    inv = record_warehouse_incoming(warehouse=wh, commodity=rice, quantity=Decimal("100.000"), actor=role_users["wh1"])
    assert inv.quantity_available == Decimal("5100.000")
    inv = deduct_warehouse_stock(warehouse=wh, commodity=rice, quantity=Decimal("100.000"), actor=role_users["wh1"])
    assert inv.quantity_available == Decimal("5000.000")

@pytest.mark.django_db
def test_warehouse_negative_stock_prevented(role_users, core_pds_data):
    with pytest.raises(InsufficientStockError):
        deduct_warehouse_stock(
            warehouse=core_pds_data["wh1"],
            commodity=core_pds_data["rice"],
            quantity=Decimal("999999.000"),
            actor=role_users["wh1"],
        )

@pytest.mark.django_db
def test_warehouse_zero_incoming_rejected(role_users, core_pds_data):
    with pytest.raises(BusinessRuleViolation):
        record_warehouse_incoming(
            warehouse=core_pds_data["wh1"],
            commodity=core_pds_data["rice"],
            quantity=Decimal("0.000"),
            actor=role_users["wh1"],
        )
