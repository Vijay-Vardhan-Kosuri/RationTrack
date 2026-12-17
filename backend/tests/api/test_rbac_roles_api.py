import pytest
from rest_framework import status
from apps.authorization.models import Role

@pytest.mark.django_db
def test_roles_list_and_set_permissions(api_client, role_users):
    api_client.force_authenticate(user=role_users["su"])
    res = api_client.get("/api/v1/rbac/roles/")
    assert res.status_code == status.HTTP_200_OK
    role = Role.objects.get(code="MANDAL_OFFICER")
    upd = api_client.post(f"/api/v1/rbac/roles/{role.id}/set-permissions/", {"permission_codes": ["beneficiaries.view"]})
    assert upd.status_code == status.HTTP_200_OK
    assert upd.data["permissions"] == ["beneficiaries.view"]
