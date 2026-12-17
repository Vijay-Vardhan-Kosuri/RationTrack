import pytest
from rest_framework import status

@pytest.mark.django_db
def test_deactivated_user_login_rejected(api_client, role_users):
    u = role_users["ben1"]
    u.is_active = False
    u.save()
    res = api_client.post("/api/v1/auth/login/", {"email": u.email, "password": "TestPass@123"})
    assert res.status_code == status.HTTP_401_UNAUTHORIZED
