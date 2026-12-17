from django.conf import settings
from django.db import models

from apps.common.models import State, TimeStampedModel
from apps.households.models import Household


class RationCardCategory(TimeStampedModel):
    """Configurable ration card category (e.g., PHH, AAY, State-specific)."""

    code = models.CharField(max_length=24, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True, default="")
    state = models.ForeignKey(
        State,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="card_categories",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]
        verbose_name_plural = "Ration card categories"

    def __str__(self):
        return f"{self.code} - {self.name}"


class RationCard(TimeStampedModel):
    """Digital & physical ration card linked to a Household."""

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
        ("SUSPENDED", "Suspended"),
        ("ACTIVE", "Active"),
        ("INACTIVE", "Inactive"),
    ]

    card_number = models.CharField(max_length=32, unique=True, db_index=True)
    household = models.OneToOneField(
        Household, on_delete=models.PROTECT, related_name="ration_card"
    )
    category = models.ForeignKey(
        RationCardCategory, on_delete=models.PROTECT, related_name="ration_cards"
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="PENDING", db_index=True
    )
    issued_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_ration_cards",
    )
    remarks = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.card_number} ({self.category.code} - {self.status})"


class RationCardHistory(TimeStampedModel):
    """Tracks status transitions and modifications on a RationCard."""

    ration_card = models.ForeignKey(
        RationCard, on_delete=models.CASCADE, related_name="history"
    )
    action = models.CharField(max_length=60)
    previous_status = models.CharField(max_length=20, blank=True, default="")
    new_status = models.CharField(max_length=20, blank=True, default="")
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
