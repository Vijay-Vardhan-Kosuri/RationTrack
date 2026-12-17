from rest_framework import serializers

from .models import (
    EntitlementItem,
    EntitlementRule,
    EntitlementScheme,
    MonthlyEntitlement,
)


class EntitlementRuleSerializer(serializers.ModelSerializer):
    commodity_name = serializers.CharField(source="commodity.name", read_only=True)
    commodity_unit = serializers.CharField(source="commodity.unit", read_only=True)

    class Meta:
        model = EntitlementRule
        fields = [
            "id",
            "scheme",
            "commodity",
            "commodity_name",
            "commodity_unit",
            "calculation_mode",
            "quantity",
            "max_cap_quantity",
            "is_active",
        ]


class EntitlementSchemeSerializer(serializers.ModelSerializer):
    category_code = serializers.CharField(source="card_category.code", read_only=True)
    rules = EntitlementRuleSerializer(many=True, read_only=True)

    class Meta:
        model = EntitlementScheme
        fields = [
            "id",
            "code",
            "name",
            "state",
            "card_category",
            "category_code",
            "effective_from",
            "effective_to",
            "is_active",
            "rules",
        ]


class EntitlementItemSerializer(serializers.ModelSerializer):
    commodity_name = serializers.CharField(source="commodity.name", read_only=True)
    commodity_unit = serializers.CharField(source="commodity.unit", read_only=True)
    remaining_quantity = serializers.DecimalField(
        max_digits=10, decimal_places=3, read_only=True
    )

    class Meta:
        model = EntitlementItem
        fields = [
            "id",
            "commodity",
            "commodity_name",
            "commodity_unit",
            "entitled_quantity",
            "claimed_quantity",
            "remaining_quantity",
        ]


class MonthlyEntitlementSerializer(serializers.ModelSerializer):
    beneficiary_code = serializers.CharField(
        source="beneficiary.beneficiary_code", read_only=True
    )
    beneficiary_name = serializers.CharField(
        source="beneficiary.full_name", read_only=True
    )
    scheme_name = serializers.CharField(source="scheme.name", read_only=True)
    items = EntitlementItemSerializer(many=True, read_only=True)

    class Meta:
        model = MonthlyEntitlement
        fields = [
            "id",
            "beneficiary",
            "beneficiary_code",
            "beneficiary_name",
            "scheme",
            "scheme_name",
            "period_month",
            "status",
            "items",
            "created_at",
        ]
