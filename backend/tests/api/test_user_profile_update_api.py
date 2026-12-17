import pytest
from rest_framework import status

@pytest.mark.django_db
def test_user_can_update_own_profile(api_client, role_users):
    api_client.force_authenticate(user=role_users["ben1"])
    res = api_client.patch("/api/v1/accounts/users/me/update/", {"full_name": "Updated Ben", "phone": "9999988888"})
    assert res.status_code == status.HTTP_200_OK
    assert res.data["full_name"] == "Updated Ben"
