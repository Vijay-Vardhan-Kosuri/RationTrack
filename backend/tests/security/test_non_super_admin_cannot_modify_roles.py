import pytest
from rest_framework import status
from apps.authorization.models import Role

@pytest.mark.django_db
def test_dso_cannot_modify_role_permissions(api_client, role_users):
    api_client.force_authenticate(user=role_users["dso1"])
    role = Role.objects.get(code="BENEFICIARY")
    res = api_client.post(f"/api/v1/rbac/roles/{role.id}/set-permissions/", {"permission_codes": ["users.manage"]})
    assert res.status_code == status.HTTP_403_FORBIDDEN
