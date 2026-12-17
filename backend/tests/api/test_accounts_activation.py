import pytest
from rest_framework import status

@pytest.mark.django_db
def test_super_admin_can_deactivate_and_activate_user(api_client, role_users):
    api_client.force_authenticate(user=role_users["su"])
    target = role_users["ben1"]
    assert api_client.post(f"/api/v1/accounts/users/{target.id}/deactivate/").status_code == status.HTTP_200_OK
    target.refresh_from_db()
    assert target.is_active is False
    assert api_client.post(f"/api/v1/accounts/users/{target.id}/activate/").status_code == status.HTTP_200_OK
    target.refresh_from_db()
    assert target.is_active is True
