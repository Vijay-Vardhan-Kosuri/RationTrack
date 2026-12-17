import pytest
from rest_framework import status
from apps.notifications.services import create_notification

@pytest.mark.django_db
def test_notifications_list_and_mark_read(api_client, role_users):
    n = create_notification(recipient=role_users["ben1"], title="Notice", message="Check entitlement")
    api_client.force_authenticate(user=role_users["ben1"])
    lst = api_client.get("/api/v1/notifications/items/")
    assert lst.status_code == status.HTTP_200_OK
    assert lst.data["count"] == 1
    assert api_client.post(f"/api/v1/notifications/items/{n.id}/mark-read/").status_code == status.HTTP_200_OK
    assert api_client.post("/api/v1/notifications/items/mark-all-read/").status_code == status.HTTP_200_OK
