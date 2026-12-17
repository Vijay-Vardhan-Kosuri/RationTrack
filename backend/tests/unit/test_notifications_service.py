import pytest
from apps.notifications.models import Notification
from apps.notifications.services import create_notification

@pytest.mark.django_db
def test_create_notification(role_users):
    n = create_notification(
        recipient=role_users["ben1"],
        title="Test Alert",
        message="Your ration is ready",
        category="ENTITLEMENT",
    )
    assert Notification.objects.filter(pk=n.pk, is_read=False).exists()
