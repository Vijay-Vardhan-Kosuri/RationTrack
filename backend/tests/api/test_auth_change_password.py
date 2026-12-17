import pytest
from rest_framework import status

@pytest.mark.django_db
def test_change_password_success_and_wrong_old(api_client, role_users):
    api_client.force_authenticate(user=role_users["ben1"])
    bad = api_client.post("/api/v1/auth/change-password/", {"old_password": "wrong", "new_password": "NewPass@123"})
    assert bad.status_code == status.HTTP_400_BAD_REQUEST
    ok = api_client.post("/api/v1/auth/change-password/", {"old_password": "TestPass@123", "new_password": "NewPass@123"})
    assert ok.status_code == status.HTTP_200_OK
