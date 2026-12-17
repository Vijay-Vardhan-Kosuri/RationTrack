from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Notification(TimeStampedModel):
    """In-app notification for RationTrack users."""

    CATEGORY_CHOICES = [
        ("BENEFICIARY", "Beneficiary"),
        ("RATION_CARD", "Ration Card"),
        ("ALLOCATION", "Stock Allocation"),
        ("LOW_STOCK", "Low Stock Alert"),
        ("ENTITLEMENT", "Monthly Entitlement"),
        ("DISTRIBUTION", "Ration Distribution"),
        ("GRIEVANCE", "Grievance"),
        ("INSPECTION", "Inspection"),
        ("SYSTEM", "System"),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    title = models.CharField(max_length=160)
    message = models.TextField()
    category = models.CharField(
        max_length=32, choices=CATEGORY_CHOICES, default="SYSTEM", db_index=True
    )
    reference_id = models.CharField(max_length=80, blank=True, default="")
    is_read = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} -> {self.recipient.email}"
