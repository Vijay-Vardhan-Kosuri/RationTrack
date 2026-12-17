from django.conf import settings
from django.db import models

from apps.common.models import District, Mandal, State, TimeStampedModel, Village


class FairPriceShop(TimeStampedModel):
    """Fair Price Shop (FPS) / Ration Shop serving beneficiaries in a village/mandal."""

    STATUS_CHOICES = [
        ("ACTIVE", "Active"),
        ("SUSPENDED", "Suspended"),
        ("INACTIVE", "Inactive"),
    ]

    shop_code = models.CharField(max_length=32, unique=True, db_index=True)
    name = models.CharField(max_length=160)
    state = models.ForeignKey(
        State, on_delete=models.PROTECT, related_name="ration_shops"
    )
    district = models.ForeignKey(
        District, on_delete=models.PROTECT, related_name="ration_shops"
    )
    mandal = models.ForeignKey(
        Mandal, on_delete=models.PROTECT, related_name="ration_shops"
    )
    village = models.ForeignKey(
        Village, on_delete=models.PROTECT, related_name="ration_shops"
    )
    address = models.CharField(max_length=255)
    dealer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="dealer_shops",
    )
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="inspected_shops",
    )
    capacity_mt = models.DecimalField(max_digits=10, decimal_places=3, default=50)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="ACTIVE", db_index=True
    )

    class Meta:
        ordering = ["shop_code"]

    def __str__(self):
        return f"{self.shop_code} - {self.name}"
