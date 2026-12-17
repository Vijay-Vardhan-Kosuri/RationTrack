from .models import Notification


def create_notification(
    *,
    recipient,
    title: str,
    message: str,
    category: str = "SYSTEM",
    reference_id: str = ""
) -> Notification | None:
    if not recipient:
        return None
    return Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        category=category,
        reference_id=reference_id,
    )
