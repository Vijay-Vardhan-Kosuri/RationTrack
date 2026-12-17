from decimal import Decimal
import pytest
from apps.common.exceptions import InsufficientStockError
from apps.inventory.services import add_shop_stock, deduct_shop_stock

@pytest.mark.django_db
def test_sequential_deductions_prevent_negative_inventory(role_users, core_pds_data):
    add_shop_stock(shop=core_pds_data["shop1"], commodity=core_pds_data["rice"], quantity=Decimal("10.000"), actor=role_users["dealer1"])
    deduct_shop_stock(shop=core_pds_data["shop1"], commodity=core_pds_data["rice"], quantity=Decimal("6.000"), actor=role_users["dealer1"])
    with pytest.raises(InsufficientStockError):
        deduct_shop_stock(shop=core_pds_data["shop1"], commodity=core_pds_data["rice"], quantity=Decimal("5.000"), actor=role_users["dealer1"])
