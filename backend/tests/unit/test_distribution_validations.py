from decimal import Decimal
import pytest
from apps.common.exceptions import BusinessRuleViolation
from apps.distributions.services import create_ration_distribution
from apps.entitlements.models import MonthlyEntitlement
from apps.entitlements.services import generate_monthly_entitlements

@pytest.mark.django_db
def test_distribution_rejects_empty_items(role_users, core_pds_data):
    generate_monthly_entitlements(period_month="2026-10", actor=role_users["dso1"])
    ent = MonthlyEntitlement.objects.get(beneficiary=core_pds_data["ben1"], period_month="2026-10")
    with pytest.raises(BusinessRuleViolation):
        create_ration_distribution(
            beneficiary=core_pds_data["ben1"], entitlement=ent, items_payload=[], dealer_user=role_users["dealer1"]
        )
