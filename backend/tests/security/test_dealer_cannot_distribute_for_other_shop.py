from decimal import Decimal
import pytest
from rest_framework import status
from apps.beneficiaries.services import approve_beneficiary
from apps.entitlements.models import MonthlyEntitlement
from apps.entitlements.services import generate_monthly_entitlements
from apps.ration_cards.services import transition_ration_card_status

@pytest.mark.django_db
def test_dealer1_blocked_from_shop2_beneficiary(api_client, role_users, core_pds_data):
    approve_beneficiary(core_pds_data["ben2"], actor=role_users["su"])
    transition_ration_card_status(core_pds_data["card2"], new_status="ACTIVE", actor=role_users["su"])
    api_client.force_authenticate(user=role_users["dealer1"])
    res = api_client.get(f"/api/v1/beneficiaries/records/{core_pds_data['ben2'].id}/")
    assert res.status_code == status.HTTP_404_NOT_FOUND
