from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.commodities.models import Commodity, CommodityBatch
from apps.common.models import TimeStampedModel
from apps.ration_shops.models import FairPriceShop
from apps.warehouses.models import Warehouse


class WarehouseInventory(TimeStampedModel):
    """Current stock level for a commodity in a warehouse."""

    warehouse = models.ForeignKey(
        Warehouse, on_delete=models.CASCADE, related_name="inventories"
    )
    commodity = models.ForeignKey(
        Commodity, on_delete=models.CASCADE, related_name="warehouse_inventories"
    )
    batch = models.ForeignKey(
        CommodityBatch,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="warehouse_stocks",
    )
    quantity_available = models.DecimalField(
        max_digits=14, decimal_places=3, default=Decimal("0.000")
    )
    reserved_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=Decimal("0.000")
    )
    reorder_level = models.DecimalField(
        max_digits=14, decimal_places=3, default=Decimal("100.000")
    )

    class Meta:
        unique_together = ("warehouse", "commodity")
        ordering = ["warehouse__name", "commodity__name"]
        verbose_name_plural = "Warehouse inventories"

    def __str__(self):
        return (
            f"{self.warehouse.code} - {self.commodity.name}: {self.quantity_available}"
        )

    @property
    def is_low_stock(self) -> bool:
        return self.quantity_available <= self.reorder_level


class ShopInventory(TimeStampedModel):
    """Current stock level for a commodity in a Fair Price Shop."""

    shop = models.ForeignKey(
        FairPriceShop, on_delete=models.CASCADE, related_name="inventories"
    )
    commodity = models.ForeignKey(
        Commodity, on_delete=models.CASCADE, related_name="shop_inventories"
    )
    quantity_available = models.DecimalField(
        max_digits=14, decimal_places=3, default=Decimal("0.000")
    )
    reorder_level = models.DecimalField(
        max_digits=14, decimal_places=3, default=Decimal("50.000")
    )

    class Meta:
        unique_together = ("shop", "commodity")
        ordering = ["shop__shop_code", "commodity__name"]
        verbose_name_plural = "Shop inventories"

    def __str__(self):
        return (
            f"{self.shop.shop_code} - {self.commodity.name}: {self.quantity_available}"
        )

    @property
    def is_low_stock(self) -> bool:
        return self.quantity_available <= self.reorder_level


class StockMovement(TimeStampedModel):
    """Detailed audit trail of every inventory movement."""

    MOVEMENT_TYPE_CHOICES = [
        ("INCOMING", "Incoming Stock"),
        ("OUTGOING", "Outgoing Dispatch"),
        ("ADJUSTMENT", "Manual Adjustment"),
        ("DISTRIBUTION", "Beneficiary Distribution"),
        ("REVERSAL", "Distribution Reversal"),
    ]

    reference_number = models.CharField(max_length=64, db_index=True)
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPE_CHOICES)
    warehouse = models.ForeignKey(
        Warehouse,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="movements",
    )
    shop = models.ForeignKey(
        FairPriceShop,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="movements",
    )
    commodity = models.ForeignKey(
        Commodity, on_delete=models.PROTECT, related_name="movements"
    )
    batch = models.ForeignKey(
        CommodityBatch, null=True, blank=True, on_delete=models.SET_NULL
    )
    quantity_delta = models.DecimalField(max_digits=14, decimal_places=3)
    balance_before = models.DecimalField(max_digits=14, decimal_places=3)
    balance_after = models.DecimalField(max_digits=14, decimal_places=3)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
