import pytest
from apps.common.exceptions import BusinessRuleViolation
from apps.ration_cards.services import renew_ration_card, transition_ration_card_status

@pytest.mark.django_db
def test_ration_card_approval_and_renewal(role_users, core_pds_data):
    card = core_pds_data["card2"]
    updated = transition_ration_card_status(card, new_status="ACTIVE", actor=role_users["dso2"])
    assert updated.status == "ACTIVE"
    assert updated.issued_date is not None
    renewed = renew_ration_card(updated, actor=role_users["dso2"], years=3)
    assert renewed.status == "ACTIVE"

@pytest.mark.django_db
def test_invalid_ration_card_transition_raises(role_users, core_pds_data):
    card = core_pds_data["card1"]
    with pytest.raises(BusinessRuleViolation):
        transition_ration_card_status(card, new_status="PENDING", actor=role_users["dso1"])
