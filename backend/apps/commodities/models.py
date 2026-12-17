from django.db import models

from apps.common.models import State, TimeStampedModel


class Commodity(TimeStampedModel):
    """Essential PDS commodity (Rice, Wheat, Sugar, Kerosene, etc.)."""

    UNIT_CHOICES = [
        ("KG", "Kilogram (kg)"),
        ("LITRE", "Litre (L)"),
        ("PACKET", "Packet"),
    ]

    code = models.CharField(max_length=24, unique=True, db_index=True)
    name = models.CharField(max_length=120, unique=True)
    category = models.CharField(max_length=60, default="FOOD_GRAIN")
    unit = models.CharField(max_length=16, choices=UNIT_CHOICES, default="KG")
    base_price_per_unit = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Commodities"

    def __str__(self):
        return f"{self.name} ({self.unit})"


class CommodityPricing(TimeStampedModel):
    """State/Category/Date-effective pricing configuration for a commodity."""

    commodity = models.ForeignKey(
        Commodity, on_delete=models.CASCADE, related_name="pricings"
    )
    state = models.ForeignKey(
        State,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="commodity_pricings",
    )
    card_category_code = models.CharField(max_length=24, default="PHH")
    subsidized_price = models.DecimalField(max_digits=10, decimal_places=2)
    effective_from = models.DateField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-effective_from"]
        unique_together = ("commodity", "state", "card_category_code", "effective_from")


class CommodityBatch(TimeStampedModel):
    """Batch tracking for commodities with optional expiry dates."""

    commodity = models.ForeignKey(
        Commodity, on_delete=models.PROTECT, related_name="batches"
    )
    batch_number = models.CharField(max_length=60, unique=True, db_index=True)
    procurement_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)
    supplier_name = models.CharField(max_length=160, blank=True, default="")
    quality_grade = models.CharField(max_length=40, default="GRADE_A")

    class Meta:
        ordering = ["-procurement_date"]
        verbose_name_plural = "Commodity batches"

    def __str__(self):
        return f"{self.batch_number} - {self.commodity.name}"
