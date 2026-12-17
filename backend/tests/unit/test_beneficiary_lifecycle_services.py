import pytest
from apps.beneficiaries.services import approve_beneficiary, deactivate_beneficiary, transfer_beneficiary_shop

@pytest.mark.django_db
def test_approve_transfer_and_deactivate_beneficiary(role_users, core_pds_data):
    ben2 = core_pds_data["ben2"]
    approve_beneficiary(ben2, actor=role_users["dso2"])
    assert ben2.approval_status == "APPROVED"
    transfer_beneficiary_shop(ben2, new_shop=core_pds_data["shop1"], actor=role_users["su"])
    assert ben2.assigned_shop == core_pds_data["shop1"]
    deactivate_beneficiary(ben2, actor=role_users["su"])
    assert ben2.approval_status == "DEACTIVATED"
    assert ben2.is_eligible is False
