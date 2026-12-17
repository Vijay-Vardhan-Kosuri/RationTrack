import pytest
from rest_framework import status

@pytest.mark.django_db
def test_locations_endpoints(api_client, role_users, geo_hierarchy):
    api_client.force_authenticate(user=role_users["dso1"])
    assert api_client.get("/api/v1/locations/states/").status_code == status.HTTP_200_OK
    assert api_client.get("/api/v1/locations/districts/").status_code == status.HTTP_200_OK
    assert api_client.get("/api/v1/locations/mandals/").status_code == status.HTTP_200_OK
    assert api_client.get("/api/v1/locations/villages/").status_code == status.HTTP_200_OK
