import pytest
from rest_framework import status

@pytest.mark.django_db
def test_beneficiary_cannot_list_or_create_users(api_client, role_users):
    api_client.force_authenticate(user=role_users["ben1"])
    assert api_client.get("/api/v1/accounts/users/").status_code == status.HTTP_403_FORBIDDEN
    assert api_client.post("/api/v1/accounts/users/", {}).status_code == status.HTTP_403_FORBIDDEN
