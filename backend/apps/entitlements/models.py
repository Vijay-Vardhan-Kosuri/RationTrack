from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.beneficiaries.models import Beneficiary
from apps.commodities.models import Commodity
from apps.common.models import State, TimeStampedModel
from apps.ration_cards.models import RationCardCategory


class EntitlementScheme(TimeStampedModel):
    """Configurable PDS scheme (e.g., NFSA-PHH, Antyodaya Anna Yojana)."""

    code = models.CharField(max_length=32, unique=True, db_index=True)
    name = models.CharField(max_length=160)
    state = models.ForeignKey(
        State,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="entitlement_schemes",
    )
    card_category = models.ForeignKey(
        RationCardCategory, on_delete=models.PROTECT, related_name="schemes"
    )
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} ({self.card_category.code})"


class EntitlementRule(TimeStampedModel):
    """Configurable commodity entitlement rule per scheme (per member or per household)."""

    CALC_MODE_CHOICES = [
        ("PER_MEMBER", "Per Household Member"),
        ("PER_HOUSEHOLD", "Flat Per Household"),
    ]

    scheme = models.ForeignKey(
        EntitlementScheme, on_delete=models.CASCADE, related_name="rules"
    )
    commodity = models.ForeignKey(
        Commodity, on_delete=models.PROTECT, related_name="entitlement_rules"
    )
    calculation_mode = models.CharField(
        max_length=20, choices=CALC_MODE_CHOICES, default="PER_MEMBER"
    )
    quantity = models.DecimalField(max_digits=10, decimal_places=3)
    max_cap_quantity = models.DecimalField(
        max_digits=10, decimal_places=3, null=True, blank=True
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("scheme", "commodity")


class MonthlyEntitlement(TimeStampedModel):
    """Monthly entitlement header for a beneficiary in a specific YYYY-MM period."""

    STATUS_CHOICES = [
        ("GENERATED", "Generated"),
        ("APPROVED", "Approved"),
        ("PARTIALLY_CLAIMED", "Partially Claimed"),
        ("CLAIMED", "Fully Claimed"),
        ("EXPIRED", "Expired"),
    ]

    beneficiary = models.ForeignKey(
        Beneficiary, on_delete=models.CASCADE, related_name="monthly_entitlements"
    )
    scheme = models.ForeignKey(
        EntitlementScheme, on_delete=models.PROTECT, related_name="monthly_entitlements"
    )
    period_month = models.CharField(max_length=7, db_index=True)  # e.g., "2026-12"
    status = models.CharField(
        max_length=24, choices=STATUS_CHOICES, default="APPROVED", db_index=True
    )
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )

    class Meta:
        unique_together = ("beneficiary", "period_month")
        ordering = ["-period_month", "beneficiary__beneficiary_code"]

    def __str__(self):
        return f"{self.beneficiary.beneficiary_code} - {self.period_month}"


class EntitlementItem(TimeStampedModel):
    """Commodity-wise entitled, claimed, and remaining quantity for a MonthlyEntitlement."""

    entitlement = models.ForeignKey(
        MonthlyEntitlement, on_delete=models.CASCADE, related_name="items"
    )
    commodity = models.ForeignKey(Commodity, on_delete=models.PROTECT)
    entitled_quantity = models.DecimalField(max_digits=10, decimal_places=3)
    claimed_quantity = models.DecimalField(
        max_digits=10, decimal_places=3, default=Decimal("0.000")
    )

    class Meta:
        unique_together = ("entitlement", "commodity")

    @property
    def remaining_quantity(self) -> Decimal:
        return max(Decimal("0.000"), self.entitled_quantity - self.claimed_quantity)
