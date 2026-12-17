from decimal import Decimal

from rest_framework import serializers

from .models import ShopInventory, StockMovement, WarehouseInventory


class WarehouseInventorySerializer(serializers.ModelSerializer):
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    warehouse_code = serializers.CharField(source="warehouse.code", read_only=True)
    commodity_name = serializers.CharField(source="commodity.name", read_only=True)
    commodity_unit = serializers.CharField(source="commodity.unit", read_only=True)
    batch_number = serializers.CharField(source="batch.batch_number", read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = WarehouseInventory
        fields = [
            "id",
            "warehouse",
            "warehouse_code",
            "warehouse_name",
            "commodity",
            "commodity_name",
            "commodity_unit",
            "batch",
            "batch_number",
            "quantity_available",
            "reserved_quantity",
            "reorder_level",
            "is_low_stock",
            "updated_at",
        ]


class ShopInventorySerializer(serializers.ModelSerializer):
    shop_name = serializers.CharField(source="shop.name", read_only=True)
    shop_code = serializers.CharField(source="shop.shop_code", read_only=True)
    commodity_name = serializers.CharField(source="commodity.name", read_only=True)
    commodity_unit = serializers.CharField(source="commodity.unit", read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = ShopInventory
        fields = [
            "id",
            "shop",
            "shop_code",
            "shop_name",
            "commodity",
            "commodity_name",
            "commodity_unit",
            "quantity_available",
            "reorder_level",
            "is_low_stock",
            "updated_at",
        ]


class StockMovementSerializer(serializers.ModelSerializer):
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    shop_code = serializers.CharField(source="shop.shop_code", read_only=True)
    commodity_name = serializers.CharField(source="commodity.name", read_only=True)
    actor_email = serializers.CharField(source="actor.email", read_only=True)

    class Meta:
        model = StockMovement
        fields = [
            "id",
            "reference_number",
            "movement_type",
            "warehouse",
            "warehouse_name",
            "shop",
            "shop_code",
            "commodity",
            "commodity_name",
            "quantity_delta",
            "balance_before",
            "balance_after",
            "actor_email",
            "notes",
            "created_at",
        ]


class IncomingStockSerializer(serializers.Serializer):
    warehouse = serializers.IntegerField()
    commodity = serializers.IntegerField()
    quantity = serializers.DecimalField(
        max_digits=14, decimal_places=3, min_value=Decimal("0.001")
    )
    batch = serializers.IntegerField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True, default="")
