import pytest
from rest_framework import status

@pytest.mark.django_db
def test_super_admin_system_config_crud(api_client, role_users):
    api_client.force_authenticate(user=role_users["su"])
    res = api_client.post("/api/v1/locations/configurations/", {"key": "DIST_DAYS", "value": "1-20", "is_public": True})
    assert res.status_code == status.HTTP_201_CREATED
