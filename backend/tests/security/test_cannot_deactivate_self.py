import pytest
from rest_framework import status

@pytest.mark.django_db
def test_super_admin_cannot_deactivate_own_account(api_client, role_users):
    api_client.force_authenticate(user=role_users["su"])
    res = api_client.post(f"/api/v1/accounts/users/{role_users['su'].id}/deactivate/")
    assert res.status_code == status.HTTP_400_BAD_REQUEST
