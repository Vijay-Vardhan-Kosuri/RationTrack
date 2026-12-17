import pytest
from apps.beneficiaries.services import check_duplicate_beneficiary, prepare_aadhaar_fields
from apps.common.exceptions import DuplicateOperationError

@pytest.mark.django_db
def test_duplicate_aadhaar_detection(core_pds_data):
    assert check_duplicate_beneficiary("111122223333") is True
    assert check_duplicate_beneficiary("999988887777") is False
    with pytest.raises(DuplicateOperationError):
        prepare_aadhaar_fields("111122223333")
