import pytest
from rest_framework import status

@pytest.mark.django_db
def test_password_reset_request_endpoint(api_client, role_users):
    res = api_client.post("/api/v1/auth/password-reset/", {"email": "ben1@test.gov"})
    assert res.status_code == status.HTTP_200_OK
    assert res.data["queued"] is True
