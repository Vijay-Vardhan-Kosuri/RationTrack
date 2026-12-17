from rest_framework import serializers

from .models import Commodity, CommodityBatch, CommodityPricing


class CommodityPricingSerializer(serializers.ModelSerializer):
    commodity_name = serializers.CharField(source="commodity.name", read_only=True)
    state_name = serializers.CharField(source="state.name", read_only=True)

    class Meta:
        model = CommodityPricing
        fields = [
            "id",
            "commodity",
            "commodity_name",
            "state",
            "state_name",
            "card_category_code",
            "subsidized_price",
            "effective_from",
            "is_active",
        ]


class CommoditySerializer(serializers.ModelSerializer):
    pricings = CommodityPricingSerializer(many=True, read_only=True)

    class Meta:
        model = Commodity
        fields = [
            "id",
            "code",
            "name",
            "category",
            "unit",
            "base_price_per_unit",
            "is_active",
            "description",
            "pricings",
            "created_at",
        ]


class CommodityBatchSerializer(serializers.ModelSerializer):
    commodity_name = serializers.CharField(source="commodity.name", read_only=True)

    class Meta:
        model = CommodityBatch
        fields = [
            "id",
            "commodity",
            "commodity_name",
            "batch_number",
            "procurement_date",
            "expiry_date",
            "supplier_name",
            "quality_grade",
            "created_at",
        ]
