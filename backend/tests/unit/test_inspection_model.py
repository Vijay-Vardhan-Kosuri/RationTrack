from datetime import date
import pytest
from apps.inspections.models import Inspection

@pytest.mark.django_db
def test_inspection_default_status(role_users, core_pds_data):
    insp = Inspection.objects.create(
        inspection_number="INSP-U-1", shop=core_pds_data["shop1"],
        inspector=role_users["insp1"], scheduled_date=date(2026, 12, 20),
    )
    assert insp.status == "SCHEDULED"
    assert insp.compliance_status == "PENDING"
