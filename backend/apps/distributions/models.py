from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.beneficiaries.models import Beneficiary
from apps.commodities.models import Commodity
from apps.common.models import TimeStampedModel
from apps.entitlements.models import MonthlyEntitlement
from apps.ration_shops.models import FairPriceShop


class Distribution(TimeStampedModel):
    """Atomic ration distribution transaction at a Fair Price Shop."""

    STATUS_CHOICES = [
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled / Reversed"),
    ]

    transaction_reference = models.CharField(max_length=64, unique=True, db_index=True)
    idempotency_key = models.CharField(
        max_length=80, unique=True, null=True, blank=True
    )
    shop = models.ForeignKey(
        FairPriceShop, on_delete=models.PROTECT, related_name="distributions"
    )
    beneficiary = models.ForeignKey(
        Beneficiary, on_delete=models.PROTECT, related_name="distributions"
    )
    entitlement = models.ForeignKey(
        MonthlyEntitlement, on_delete=models.PROTECT, related_name="distributions"
    )
    dealer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="recorded_distributions",
    )
    beneficiary_confirmed = models.BooleanField(default=True)
    total_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="COMPLETED", db_index=True
    )
    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="cancelled_distributions",
    )
    cancellation_reason = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.transaction_reference} - {self.beneficiary.beneficiary_code}"


class DistributionItem(TimeStampedModel):
    """Line item for each commodity distributed in a Distribution transaction."""

    distribution = models.ForeignKey(
        Distribution, on_delete=models.CASCADE, related_name="items"
    )
    commodity = models.ForeignKey(Commodity, on_delete=models.PROTECT)
    quantity_distributed = models.DecimalField(max_digits=10, decimal_places=3)
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    line_total = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )

    class Meta:
        unique_together = ("distribution", "commodity")
