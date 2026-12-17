from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel
from apps.ration_shops.models import FairPriceShop


class Inspection(TimeStampedModel):
    """Scheduled or ad-hoc Fair Price Shop compliance inspection."""

    STATUS_CHOICES = [
        ("SCHEDULED", "Scheduled"),
        ("IN_PROGRESS", "In Progress"),
        ("COMPLETED", "Completed"),
        ("FOLLOW_UP_REQUIRED", "Follow-up Required"),
    ]

    COMPLIANCE_CHOICES = [
        ("PENDING", "Pending"),
        ("COMPLIANT", "Compliant"),
        ("MINOR_IRREGULARITY", "Minor Irregularity"),
        ("MAJOR_VIOLATION", "Major Violation"),
    ]

    inspection_number = models.CharField(max_length=40, unique=True, db_index=True)
    shop = models.ForeignKey(
        FairPriceShop, on_delete=models.PROTECT, related_name="inspections"
    )
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="inspections"
    )
    scheduled_date = models.DateField()
    completed_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=24, choices=STATUS_CHOICES, default="SCHEDULED", db_index=True
    )
    compliance_status = models.CharField(
        max_length=24, choices=COMPLIANCE_CHOICES, default="PENDING"
    )
    stock_verified = models.BooleanField(default=False)
    records_verified = models.BooleanField(default=False)
    irregularities_found = models.TextField(blank=True, default="")
    remarks = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-scheduled_date", "-created_at"]

    def __str__(self):
        return f"{self.inspection_number} - {self.shop.shop_code}"


class InspectionChecklist(TimeStampedModel):
    """Individual checklist item recorded during an Inspection."""

    inspection = models.ForeignKey(
        Inspection, on_delete=models.CASCADE, related_name="checklist_items"
    )
    criterion = models.CharField(max_length=200)
    passed = models.BooleanField(default=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["id"]
