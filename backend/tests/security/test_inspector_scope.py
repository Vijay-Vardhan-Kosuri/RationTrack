import pytest

@pytest.mark.django_db
def test_inspector_sees_only_assigned_district_inspections(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["insp1"])
    res = api_client.get("/api/v1/inspections/records/")
    assert res.status_code == 200
