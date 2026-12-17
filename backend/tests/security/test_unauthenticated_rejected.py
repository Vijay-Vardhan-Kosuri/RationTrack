import pytest
from rest_framework import status

@pytest.mark.django_db
@pytest.mark.parametrize("url", [
    "/api/v1/accounts/users/",
    "/api/v1/beneficiaries/records/",
    "/api/v1/ration-cards/cards/",
    "/api/v1/warehouses/warehouses/",
    "/api/v1/allocations/requests/",
    "/api/v1/distributions/records/",
    "/api/v1/audit/logs/",
])
def test_protected_endpoints_reject_anonymous(api_client, url):
    assert api_client.get(url).status_code == status.HTTP_401_UNAUTHORIZED
