from rest_framework import serializers

from apps.common.utils import generate_reference_code

from .models import Inspection, InspectionChecklist


class InspectionChecklistSerializer(serializers.ModelSerializer):
    class Meta:
        model = InspectionChecklist
        fields = ["id", "criterion", "passed", "notes"]


class InspectionSerializer(serializers.ModelSerializer):
    shop_code = serializers.CharField(source="shop.shop_code", read_only=True)
    shop_name = serializers.CharField(source="shop.name", read_only=True)
    inspector_name = serializers.CharField(source="inspector.full_name", read_only=True)
    checklist_items = InspectionChecklistSerializer(many=True, read_only=True)

    class Meta:
        model = Inspection
        fields = [
            "id",
            "inspection_number",
            "shop",
            "shop_code",
            "shop_name",
            "inspector",
            "inspector_name",
            "scheduled_date",
            "completed_date",
            "status",
            "compliance_status",
            "stock_verified",
            "records_verified",
            "irregularities_found",
            "remarks",
            "checklist_items",
            "created_at",
        ]
        read_only_fields = ["inspection_number", "created_at"]

    def create(self, validated_data):
        validated_data["inspection_number"] = generate_reference_code("INSP")
        return super().create(validated_data)
