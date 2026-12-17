from rest_framework import serializers

from apps.common.utils import generate_reference_code

from .models import StockAllocation, StockRequest, StockTransfer


class StockTransferSerializer(serializers.ModelSerializer):
    dispatched_by_email = serializers.CharField(
        source="dispatched_by.email", read_only=True
    )
    received_by_email = serializers.CharField(
        source="received_by.email", read_only=True
    )

    class Meta:
        model = StockTransfer
        fields = [
            "id",
            "transfer_number",
            "status",
            "dispatched_at",
            "dispatched_by_email",
            "received_at",
            "received_by_email",
            "vehicle_number",
            "notes",
        ]


class StockAllocationSerializer(serializers.ModelSerializer):
    transfer = StockTransferSerializer(read_only=True)

    class Meta:
        model = StockAllocation
        fields = [
            "id",
            "allocation_number",
            "allocated_quantity",
            "allocated_by",
            "transfer",
            "created_at",
        ]


class StockRequestSerializer(serializers.ModelSerializer):
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    shop_name = serializers.CharField(source="shop.name", read_only=True)
    shop_code = serializers.CharField(source="shop.shop_code", read_only=True)
    commodity_name = serializers.CharField(source="commodity.name", read_only=True)
    commodity_unit = serializers.CharField(source="commodity.unit", read_only=True)
    requested_by_email = serializers.CharField(
        source="requested_by.email", read_only=True
    )
    allocation = StockAllocationSerializer(read_only=True)

    class Meta:
        model = StockRequest
        fields = [
            "id",
            "request_number",
            "warehouse",
            "warehouse_name",
            "shop",
            "shop_code",
            "shop_name",
            "commodity",
            "commodity_name",
            "commodity_unit",
            "requested_quantity",
            "approved_quantity",
            "status",
            "requested_by",
            "requested_by_email",
            "approved_by",
            "remarks",
            "allocation",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "request_number",
            "approved_quantity",
            "status",
            "requested_by",
            "approved_by",
        ]

    def create(self, validated_data):
        validated_data["request_number"] = generate_reference_code("REQ")
        validated_data["requested_by"] = self.context["request"].user
        return super().create(validated_data)
