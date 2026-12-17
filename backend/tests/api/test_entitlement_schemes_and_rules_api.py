import pytest
from rest_framework import status

@pytest.mark.django_db
def test_entitlement_schemes_and_rules_endpoints(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["sa"])
    assert api_client.get("/api/v1/entitlements/schemes/").status_code == status.HTTP_200_OK
    assert api_client.get("/api/v1/entitlements/rules/").status_code == status.HTTP_200_OK
