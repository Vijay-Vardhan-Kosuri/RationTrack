import pytest
from rest_framework import status

@pytest.mark.django_db
def test_create_household_and_member(api_client, role_users, geo_hierarchy):
    api_client.force_authenticate(user=role_users["mso1"])
    res = api_client.post("/api/v1/households/households/", {
        "household_code": "HH-API-99", "head_name": "Kiran Rao", "address_line": "Lane 9",
        "state": geo_hierarchy["state"].id, "district": geo_hierarchy["district1"].id,
        "mandal": geo_hierarchy["mandal1"].id, "village": geo_hierarchy["village1"].id,
    })
    assert res.status_code == status.HTTP_201_CREATED
    mem = api_client.post("/api/v1/households/members/", {
        "household": res.data["id"], "full_name": "Kiran Rao", "relationship": "HEAD",
        "gender": "M", "age": 34, "aadhaar_input": "555566667777",
    })
    assert mem.status_code == status.HTTP_201_CREATED
    assert mem.data["aadhaar_masked"] == "XXXX-XXXX-7777"
