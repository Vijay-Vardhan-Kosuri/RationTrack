import pytest
from apps.households.models import Household

@pytest.mark.django_db
def test_household_soft_delete_and_restore(core_pds_data):
    hh = core_pds_data["hh1"]
    hh.soft_delete()
    assert Household.objects.filter(pk=hh.pk).count() == 0
    assert Household.all_objects.filter(pk=hh.pk).count() == 1
    hh.restore()
    assert Household.objects.filter(pk=hh.pk).count() == 1
