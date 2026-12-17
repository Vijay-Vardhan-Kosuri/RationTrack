import pytest
from apps.authorization.models import Permission, Role
from apps.authorization.services import ensure_default_rbac

@pytest.mark.django_db
def test_ensure_default_rbac_is_idempotent(rbac_setup):
    ensure_default_rbac()
    assert Role.objects.count() == 8
    assert Permission.objects.count() >= 15
