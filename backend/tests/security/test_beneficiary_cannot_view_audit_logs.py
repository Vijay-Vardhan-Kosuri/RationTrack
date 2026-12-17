import pytest
from rest_framework import status

@pytest.mark.django_db
def test_beneficiary_and_dealer_cannot_view_audit_logs(api_client, role_users):
    for uname in ("ben1", "dealer1", "wh1"):
        api_client.force_authenticate(user=role_users[uname])
        assert api_client.get("/api/v1/audit/logs/").status_code == status.HTTP_403_FORBIDDEN
