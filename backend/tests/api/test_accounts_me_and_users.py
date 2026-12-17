import pytest
from rest_framework import status

@pytest.mark.django_db
def test_user_me_and_admin_user_list(api_client, role_users):
    api_client.force_authenticate(user=role_users["su"])
    me = api_client.get("/api/v1/accounts/users/me/")
    assert me.status_code == status.HTTP_200_OK
    assert me.data["role_code"] == "SUPER_ADMIN"
    lst = api_client.get("/api/v1/accounts/users/")
    assert lst.status_code == status.HTTP_200_OK
    assert lst.data["count"] >= 5
