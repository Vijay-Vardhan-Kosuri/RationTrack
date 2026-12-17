import pytest
from rest_framework import status

@pytest.mark.django_db
def test_beneficiary_cannot_trigger_entitlement_generation(api_client, role_users):
    api_client.force_authenticate(user=role_users["ben1"])
    res = api_client.post("/api/v1/entitlements/monthly/generate/", {"period_month": "2026-12"})
    assert res.status_code == status.HTTP_403_FORBIDDEN
