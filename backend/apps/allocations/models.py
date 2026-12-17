from django.conf import settings
from django.db import models

from apps.commodities.models import Commodity
from apps.common.models import TimeStampedModel
from apps.ration_shops.models import FairPriceShop
from apps.warehouses.models import Warehouse


class StockRequest(TimeStampedModel):
    """Stock allocation request from a Fair Price Shop or Mandal Officer."""

    STATUS_CHOICES = [
        ("PENDING", "Pending Approval"),
        ("APPROVED", "Approved"),
        ("DISPATCHED", "Dispatched"),
        ("RECEIVED", "Received & Confirmed"),
        ("REJECTED", "Rejected"),
        ("CANCELLED", "Cancelled"),
    ]

    request_number = models.CharField(max_length=40, unique=True, db_index=True)
    warehouse = models.ForeignKey(
        Warehouse, on_delete=models.PROTECT, related_name="stock_requests"
    )
    shop = models.ForeignKey(
        FairPriceShop, on_delete=models.PROTECT, related_name="stock_requests"
    )
    commodity = models.ForeignKey(
        Commodity, on_delete=models.PROTECT, related_name="stock_requests"
    )
    requested_quantity = models.DecimalField(max_digits=14, decimal_places=3)
    approved_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, null=True, blank=True
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="PENDING", db_index=True
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="stock_requests",
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_stock_requests",
    )
    remarks = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.request_number} ({self.status})"


class StockAllocation(TimeStampedModel):
    """Approved allocation record linked to a StockRequest."""

    stock_request = models.OneToOneField(
        StockRequest, on_delete=models.CASCADE, related_name="allocation"
    )
    allocation_number = models.CharField(max_length=40, unique=True, db_index=True)
    allocated_quantity = models.DecimalField(max_digits=14, decimal_places=3)
    allocated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    class Meta:
        ordering = ["-created_at"]


class StockTransfer(TimeStampedModel):
    """Dispatch and receipt tracking for an approved StockAllocation."""

    STATUS_CHOICES = [
        ("DISPATCHED", "Dispatched"),
        ("IN_TRANSIT", "In Transit"),
        ("RECEIVED", "Received"),
        ("CANCELLED", "Cancelled"),
    ]

    transfer_number = models.CharField(max_length=40, unique=True, db_index=True)
    allocation = models.OneToOneField(
        StockAllocation, on_delete=models.CASCADE, related_name="transfer"
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="DISPATCHED", db_index=True
    )
    dispatched_at = models.DateTimeField(auto_now_add=True)
    dispatched_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="dispatched_transfers",
    )
    received_at = models.DateTimeField(null=True, blank=True)
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="received_transfers",
    )
    vehicle_number = models.CharField(max_length=40, blank=True, default="")
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
