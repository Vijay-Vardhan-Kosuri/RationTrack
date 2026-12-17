from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.beneficiaries.models import Beneficiary
from apps.commodities.models import Commodity
from apps.common.models import TimeStampedModel
from apps.ration_shops.models import FairPriceShop
from apps.warehouses.models import Warehouse


class Transaction(TimeStampedModel):
    """Complete immutable ledger of all PDS stock and distribution transactions."""

    TYPE_CHOICES = [
        ("STOCK_RECEIVED", "Stock Received"),
        ("STOCK_TRANSFERRED", "Stock Transferred"),
        ("STOCK_ALLOCATED", "Stock Allocated"),
        ("STOCK_ADJUSTED", "Stock Adjusted"),
        ("RATION_DISTRIBUTED", "Ration Distributed"),
        ("DISTRIBUTION_REVERSED", "Distribution Reversed"),
        ("ENTITLEMENT_GENERATED", "Entitlement Generated"),
        ("BENEFICIARY_REASSIGNED", "Beneficiary Reassigned"),
    ]

    STATUS_CHOICES = [
        ("COMPLETED", "Completed"),
        ("REVERSED", "Reversed"),
        ("FAILED", "Failed"),
    ]

    reference_number = models.CharField(max_length=64, unique=True, db_index=True)
    transaction_type = models.CharField(
        max_length=32, choices=TYPE_CHOICES, db_index=True
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    warehouse = models.ForeignKey(
        Warehouse,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="transactions",
    )
    shop = models.ForeignKey(
        FairPriceShop,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="transactions",
    )
    beneficiary = models.ForeignKey(
        Beneficiary,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="transactions",
    )
    commodity = models.ForeignKey(
        Commodity,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="transactions",
    )
    quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=Decimal("0.000")
    )
    previous_balance = models.DecimalField(
        max_digits=14, decimal_places=3, default=Decimal("0.000")
    )
    updated_balance = models.DecimalField(
        max_digits=14, decimal_places=3, default=Decimal("0.000")
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="COMPLETED"
    )
    audit_reference = models.CharField(max_length=80, blank=True, default="")
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference_number} ({self.transaction_type})"
