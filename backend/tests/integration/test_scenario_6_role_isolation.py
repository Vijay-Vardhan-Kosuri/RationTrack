import pytest

@pytest.mark.django_db
def test_scenario_6_multi_role_isolation(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["su"])
    assert api_client.get("/api/v1/beneficiaries/records/").data["count"] == 2
    api_client.force_authenticate(user=role_users["dso1"])
    assert api_client.get("/api/v1/beneficiaries/records/").data["count"] == 1
    api_client.force_authenticate(user=role_users["ben1"])
    assert api_client.get("/api/v1/beneficiaries/records/").data["count"] == 1
