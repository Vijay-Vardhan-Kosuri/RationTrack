import pytest
from rest_framework import status

@pytest.mark.django_db
def test_jwt_token_refresh(api_client, role_users):
    login = api_client.post("/api/v1/auth/login/", {"email": "ben1@test.gov", "password": "TestPass@123"})
    res = api_client.post("/api/v1/auth/refresh/", {"refresh": login.data["refresh"]})
    assert res.status_code == status.HTTP_200_OK
    assert "access" in res.data
