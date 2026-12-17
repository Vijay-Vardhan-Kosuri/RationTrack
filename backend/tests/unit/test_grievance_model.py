import pytest
from apps.grievances.models import Grievance

@pytest.mark.django_db
def test_grievance_default_status(core_pds_data):
    g = Grievance.objects.create(
        reference_number="GRV-U-1", beneficiary=core_pds_data["ben1"],
        shop=core_pds_data["shop1"], subject="Test", description="Desc",
    )
    assert g.status == "SUBMITTED"
    assert "GRV-U-1" in str(g)
