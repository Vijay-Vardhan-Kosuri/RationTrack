import pytest

@pytest.mark.django_db
def test_beneficiary_api_masks_aadhaar_and_hides_digest(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["su"])
    res = api_client.get(f"/api/v1/beneficiaries/records/{core_pds_data['ben1'].id}/")
    assert res.data["aadhaar_masked"] == "XXXX-XXXX-3333"
    assert "aadhaar_digest" not in res.data
    assert "111122223333" not in str(res.data)
