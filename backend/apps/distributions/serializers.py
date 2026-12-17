from decimal import Decimal

from rest_framework import serializers

from .models import Distribution, DistributionItem


class DistributionItemSerializer(serializers.ModelSerializer):
    commodity_name = serializers.CharField(source="commodity.name", read_only=True)
    commodity_unit = serializers.CharField(source="commodity.unit", read_only=True)

    class Meta:
        model = DistributionItem
        fields = [
            "id",
            "commodity",
            "commodity_name",
            "commodity_unit",
            "quantity_distributed",
            "unit_price",
            "line_total",
        ]


class DistributionSerializer(serializers.ModelSerializer):
    shop_name = serializers.CharField(source="shop.name", read_only=True)
    shop_code = serializers.CharField(source="shop.shop_code", read_only=True)
    beneficiary_code = serializers.CharField(
        source="beneficiary.beneficiary_code", read_only=True
    )
    beneficiary_name = serializers.CharField(
        source="beneficiary.full_name", read_only=True
    )
    dealer_name = serializers.CharField(source="dealer.full_name", read_only=True)
    period_month = serializers.CharField(
        source="entitlement.period_month", read_only=True
    )
    items = DistributionItemSerializer(many=True, read_only=True)

    class Meta:
        model = Distribution
        fields = [
            "id",
            "transaction_reference",
            "shop",
            "shop_code",
            "shop_name",
            "beneficiary",
            "beneficiary_code",
            "beneficiary_name",
            "entitlement",
            "period_month",
            "dealer",
            "dealer_name",
            "beneficiary_confirmed",
            "total_amount",
            "status",
            "cancellation_reason",
            "items",
            "created_at",
        ]


class DistributionCreateItemSerializer(serializers.Serializer):
    commodity = serializers.IntegerField()
    quantity = serializers.DecimalField(
        max_digits=10, decimal_places=3, min_value=Decimal("0.001")
    )


class DistributionCreateSerializer(serializers.Serializer):
    beneficiary = serializers.IntegerField()
    entitlement = serializers.IntegerField()
    idempotency_key = serializers.CharField(
        required=False, allow_blank=True, allow_null=True
    )
    beneficiary_confirmed = serializers.BooleanField(default=True)
    items = DistributionCreateItemSerializer(many=True)
