import pytest
from rest_framework import status

@pytest.mark.django_db
def test_generate_and_list_entitlements(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["dso1"])
    gen = api_client.post("/api/v1/entitlements/monthly/generate/", {"period_month": "2026-12"})
    assert gen.status_code == status.HTTP_201_CREATED
    lst = api_client.get("/api/v1/entitlements/monthly/")
    assert lst.status_code == status.HTTP_200_OK
    assert lst.data["count"] >= 1
