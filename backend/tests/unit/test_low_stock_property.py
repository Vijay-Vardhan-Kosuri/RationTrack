from decimal import Decimal
import pytest
from apps.inventory.models import ShopInventory

@pytest.mark.django_db
def test_shop_low_stock_flag(core_pds_data):
    inv = ShopInventory.objects.create(
        shop=core_pds_data["shop1"], commodity=core_pds_data["sugar"],
        quantity_available=Decimal("10.000"), reorder_level=Decimal("25.000"),
    )
    assert inv.is_low_stock is True
