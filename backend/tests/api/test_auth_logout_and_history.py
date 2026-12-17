import pytest
from rest_framework import status

@pytest.mark.django_db
def test_login_history_and_logout(api_client, role_users):
    login = api_client.post("/api/v1/auth/login/", {"email": "dso1@test.gov", "password": "TestPass@123"})
    access = login.data["access"]
    refresh = login.data["refresh"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    hist = api_client.get("/api/v1/auth/login-history/")
    assert hist.status_code == status.HTTP_200_OK
    assert len(hist.data) >= 1
    out = api_client.post("/api/v1/auth/logout/", {"refresh": refresh})
    assert out.status_code == status.HTTP_200_OK
