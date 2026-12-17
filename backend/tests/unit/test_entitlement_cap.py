from decimal import Decimal
import pytest
from apps.entitlements.models import EntitlementRule, MonthlyEntitlement
from apps.entitlements.services import generate_monthly_entitlements

@pytest.mark.django_db
def test_entitlement_max_cap_respected(role_users, core_pds_data):
    rule = EntitlementRule.objects.get(scheme=core_pds_data["scheme"], commodity=core_pds_data["rice"])
    rule.max_cap_quantity = Decimal("7.000")
    rule.save()
    generate_monthly_entitlements(period_month="2026-09", actor=role_users["dso1"])
    ent = MonthlyEntitlement.objects.get(beneficiary=core_pds_data["ben1"], period_month="2026-09")
    assert ent.items.get(commodity=core_pds_data["rice"]).entitled_quantity == Decimal("7.000")
