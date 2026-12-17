import pytest
from rest_framework import status


@pytest.mark.django_db
def test_dealer_cannot_access_other_shop_beneficiaries(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["dealer1"])
    res = api_client.get("/api/v1/beneficiaries/records/")
    assert res.status_code == status.HTTP_200_OK
    codes = [item["beneficiary_code"] for item in res.data["results"]]
    assert "BEN-001" in codes
    assert "BEN-002" not in codes


@pytest.mark.django_db
def test_district_officer_cannot_access_other_district_beneficiaries(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["dso1"])
    res = api_client.get("/api/v1/beneficiaries/records/")
    assert res.status_code == status.HTTP_200_OK
    codes = [item["beneficiary_code"] for item in res.data["results"]]
    assert "BEN-001" in codes
    assert "BEN-002" not in codes


@pytest.mark.django_db
def test_beneficiary_cannot_access_other_beneficiary(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["ben1"])
    res = api_client.get(f"/api/v1/beneficiaries/records/{core_pds_data['ben2'].id}/")
    assert res.status_code == status.HTTP_404_NOT_FOUND
