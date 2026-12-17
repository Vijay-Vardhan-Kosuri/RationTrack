import pytest
from rest_framework import status


@pytest.mark.django_db
def test_login_success_and_jwt_tokens(api_client, role_users):
    res = api_client.post("/api/v1/auth/login/", {"email": "superadmin@test.gov", "password": "TestPass@123"})
    assert res.status_code == status.HTTP_200_OK
    assert "access" in res.data
    assert "refresh" in res.data
    assert res.data["user"]["role_code"] == "SUPER_ADMIN"


@pytest.mark.django_db
def test_login_invalid_credentials_rejected(api_client, role_users):
    res = api_client.post("/api/v1/auth/login/", {"email": "superadmin@test.gov", "password": "WrongPassword"})
    assert res.status_code == status.HTTP_401_UNAUTHORIZED
