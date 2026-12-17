from decimal import Decimal
import pytest
from apps.common.exceptions import InsufficientStockError
from apps.inventory.services import add_shop_stock, deduct_shop_stock

@pytest.mark.django_db
def test_shop_stock_add_and_deduct(role_users, core_pds_data):
    shop = core_pds_data["shop1"]
    rice = core_pds_data["rice"]
    inv = add_shop_stock(shop=shop, commodity=rice, quantity=Decimal("50.000"), actor=role_users["dealer1"])
    assert inv.quantity_available == Decimal("50.000")
    inv = deduct_shop_stock(shop=shop, commodity=rice, quantity=Decimal("20.000"), actor=role_users["dealer1"])
    assert inv.quantity_available == Decimal("30.000")
    with pytest.raises(InsufficientStockError):
        deduct_shop_stock(shop=shop, commodity=rice, quantity=Decimal("40.000"), actor=role_users["dealer1"])
