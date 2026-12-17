import pytest
from rest_framework import status

@pytest.mark.django_db
def test_openapi_schema_and_swagger_ui(api_client):
    assert api_client.get("/api/schema/").status_code == status.HTTP_200_OK
    assert api_client.get("/api/docs/").status_code == status.HTTP_200_OK
