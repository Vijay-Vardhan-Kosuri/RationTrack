import pytest
from rest_framework import status
from apps.audit.services import record_audit_log

@pytest.mark.django_db
def test_audit_logs_read_only_api(api_client, role_users):
    record_audit_log(actor=role_users["su"], action="API_AUDIT_TEST", target_model="User", target_id="1")
    api_client.force_authenticate(user=role_users["su"])
    res = api_client.get("/api/v1/audit/logs/")
    assert res.status_code == status.HTTP_200_OK
    assert res.data["count"] >= 1
    # Audit logs must not allow POST/DELETE
    assert api_client.post("/api/v1/audit/logs/", {}).status_code == status.HTTP_405_METHOD_NOT_ALLOWED
