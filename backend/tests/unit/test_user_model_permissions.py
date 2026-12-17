import pytest

@pytest.mark.django_db
def test_super_admin_has_wildcard_permission(role_users):
    su = role_users["su"]
    assert su.is_super_admin is True
    assert su.has_perm_code("any.arbitrary.permission") is True

@pytest.mark.django_db
def test_dealer_has_distribution_permission(role_users):
    dealer = role_users["dealer1"]
    assert dealer.has_perm_code("distributions.create") is True
    assert dealer.has_perm_code("roles.manage") is False
