from decimal import Decimal
import pytest
from apps.inventory.models import StockMovement

@pytest.mark.django_db
def test_stock_movement_recorded_on_fixture(core_pds_data):
    assert StockMovement.objects.filter(warehouse=core_pds_data["wh1"]).count() >= 2
