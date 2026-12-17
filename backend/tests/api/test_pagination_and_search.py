import pytest
from rest_framework import status

@pytest.mark.django_db
def test_beneficiaries_search_and_pagination(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["su"])
    res = api_client.get("/api/v1/beneficiaries/records/?search=BEN-001&page=1&page_size=10")
    assert res.status_code == status.HTTP_200_OK
    assert res.data["count"] == 1
