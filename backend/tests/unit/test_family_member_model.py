import pytest
from apps.households.models import FamilyMember

@pytest.mark.django_db
def test_household_member_count(core_pds_data):
    hh = core_pds_data["hh1"]
    assert hh.member_count == 2
    FamilyMember.objects.create(household=hh, full_name="Child One", relationship="CHILD", gender="M", age=10)
    assert hh.member_count == 3
