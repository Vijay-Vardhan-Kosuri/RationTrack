import pytest
from apps.beneficiaries.services import approve_beneficiary
from apps.notifications.models import Notification

@pytest.mark.django_db
def test_beneficiary_approval_triggers_notification(role_users, core_pds_data):
    approve_beneficiary(core_pds_data["ben2"], actor=role_users["su"])
    assert Notification.objects.filter(recipient=role_users["ben2"], category="BENEFICIARY").exists()
