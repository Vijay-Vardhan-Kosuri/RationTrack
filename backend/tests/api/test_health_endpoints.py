import pytest
from rest_framework import status

@pytest.mark.django_db
def test_health_and_readiness_endpoints(api_client):
    assert api_client.get("/health/").status_code == status.HTTP_200_OK
    assert api_client.get("/ready/").status_code == status.HTTP_200_OK
