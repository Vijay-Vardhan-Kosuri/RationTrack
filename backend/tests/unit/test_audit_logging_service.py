import pytest
from apps.audit.models import AuditLog
from apps.audit.services import record_audit_log

@pytest.mark.django_db
def test_record_audit_log_creates_entry(role_users):
    entry = record_audit_log(
        actor=role_users["dso1"],
        action="TEST_ACTION",
        target_model="Beneficiary",
        target_id="42",
        previous_values={"status": "PENDING"},
        new_values={"status": "APPROVED"},
        reference_id="REF-42",
    )
    assert AuditLog.objects.filter(pk=entry.pk, action="TEST_ACTION").exists()
    assert entry.actor_email == "dso1@test.gov"
