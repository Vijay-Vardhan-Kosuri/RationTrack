import pytest
from apps.commodities.models import CommodityPricing

@pytest.mark.django_db
def test_commodity_and_pricing_exist(core_pds_data):
    rice = core_pds_data["rice"]
    assert rice.unit == "KG"
    assert CommodityPricing.objects.filter(commodity=rice, card_category_code="PHH").exists()
