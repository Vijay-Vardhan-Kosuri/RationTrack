from rest_framework import serializers

from .models import Transaction


class TransactionSerializer(serializers.ModelSerializer):
    actor_email = serializers.CharField(source="actor.email", read_only=True)
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    shop_name = serializers.CharField(source="shop.name", read_only=True)
    shop_code = serializers.CharField(source="shop.shop_code", read_only=True)
    beneficiary_name = serializers.CharField(
        source="beneficiary.full_name", read_only=True
    )
    commodity_name = serializers.CharField(source="commodity.name", read_only=True)
    commodity_unit = serializers.CharField(source="commodity.unit", read_only=True)

    class Meta:
        model = Transaction
        fields = [
            "id",
            "reference_number",
            "transaction_type",
            "actor",
            "actor_email",
            "warehouse",
            "warehouse_name",
            "shop",
            "shop_name",
            "shop_code",
            "beneficiary",
            "beneficiary_name",
            "commodity",
            "commodity_name",
            "commodity_unit",
            "quantity",
            "previous_balance",
            "updated_balance",
            "status",
            "audit_reference",
            "notes",
            "created_at",
        ]
