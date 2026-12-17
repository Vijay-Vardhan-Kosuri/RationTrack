from django.conf import settings
from django.db import models

from apps.beneficiaries.models import Beneficiary
from apps.common.models import TimeStampedModel
from apps.ration_shops.models import FairPriceShop


class Grievance(TimeStampedModel):
    """Beneficiary grievance/complaint with full lifecycle tracking."""

    CATEGORY_CHOICES = [
        ("SHORT_WEIGHT", "Short Weight / Quantity"),
        ("STOCK_UNAVAILABLE", "Stock Unavailable"),
        ("QUALITY_ISSUE", "Commodity Quality Issue"),
        ("CARD_ISSUE", "Ration Card Issue"),
        ("DEALER_BEHAVIOR", "Dealer Misconduct"),
        ("OVERCHARGING", "Overcharging"),
        ("OTHER", "Other"),
    ]

    PRIORITY_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("CRITICAL", "Critical"),
    ]

    STATUS_CHOICES = [
        ("SUBMITTED", "Submitted"),
        ("ASSIGNED", "Assigned"),
        ("UNDER_REVIEW", "Under Review"),
        ("IN_PROGRESS", "In Progress"),
        ("RESOLVED", "Resolved"),
        ("REJECTED", "Rejected"),
        ("REOPENED", "Reopened"),
    ]

    reference_number = models.CharField(max_length=40, unique=True, db_index=True)
    beneficiary = models.ForeignKey(
        Beneficiary, on_delete=models.CASCADE, related_name="grievances"
    )
    shop = models.ForeignKey(
        FairPriceShop,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="grievances",
    )
    category = models.CharField(
        max_length=32, choices=CATEGORY_CHOICES, default="OTHER", db_index=True
    )
    priority = models.CharField(
        max_length=16, choices=PRIORITY_CHOICES, default="MEDIUM", db_index=True
    )
    subject = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="SUBMITTED", db_index=True
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_grievances",
    )
    resolution_notes = models.TextField(blank=True, default="")
    escalated = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference_number} ({self.status})"


class GrievanceComment(TimeStampedModel):
    """Officer or beneficiary comment / status history entry on a Grievance."""

    grievance = models.ForeignKey(
        Grievance, on_delete=models.CASCADE, related_name="comments"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    comment = models.TextField()
    status_snapshot = models.CharField(max_length=20, blank=True, default="")

    class Meta:
        ordering = ["created_at"]
