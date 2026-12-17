from django.conf import settings
from django.db import models

from apps.common.models import District, State, TimeStampedModel


class Warehouse(TimeStampedModel):
    """Government PDS storage warehouse."""

    code = models.CharField(max_length=32, unique=True, db_index=True)
    name = models.CharField(max_length=160)
    state = models.ForeignKey(
        State, on_delete=models.PROTECT, related_name="warehouses"
    )
    district = models.ForeignKey(
        District, on_delete=models.PROTECT, related_name="warehouses"
    )
    address = models.CharField(max_length=255)
    capacity_mt = models.DecimalField(max_digits=12, decimal_places=3, default=500)
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="managed_warehouses",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} - {self.name}"
