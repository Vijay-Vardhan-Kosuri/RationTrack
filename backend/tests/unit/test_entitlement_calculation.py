from decimal import Decimal
import pytest
from apps.common.exceptions import BusinessRuleViolation
from apps.entitlements.models import MonthlyEntitlement
from apps.entitlements.services import generate_monthly_entitlements

@pytest.mark.django_db
def test_entitlement_per_member_calculation(role_users, core_pds_data):
    res = generate_monthly_entitlements(period_month="2026-11", actor=role_users["dso1"])
    assert res["created"] == 1
    ent = MonthlyEntitlement.objects.get(beneficiary=core_pds_data["ben1"], period_month="2026-11")
    rice_item = ent.items.get(commodity=core_pds_data["rice"])
    # 2 members * 5 KG = 10 KG
    assert rice_item.entitled_quantity == Decimal("10.000")
    assert rice_item.remaining_quantity == Decimal("10.000")

@pytest.mark.django_db
def test_invalid_period_month_raises(role_users):
    with pytest.raises(BusinessRuleViolation):
        generate_monthly_entitlements(period_month="invalid", actor=role_users["dso1"])
