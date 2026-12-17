import pytest
from apps.authorization.services import scope_queryset_for_user
from apps.beneficiaries.models import Beneficiary

@pytest.mark.django_db
def test_scope_queryset_for_super_admin_and_dso(role_users, core_pds_data):
    all_qs = Beneficiary.objects.all()
    assert scope_queryset_for_user(all_qs, role_users["su"]).count() == 2
    assert scope_queryset_for_user(all_qs, role_users["dso1"]).count() == 1
