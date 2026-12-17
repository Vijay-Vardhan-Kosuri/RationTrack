from rest_framework import serializers

from apps.common.utils import generate_reference_code

from .models import Beneficiary
from .services import prepare_aadhaar_fields


class BeneficiarySerializer(serializers.ModelSerializer):
    aadhaar_input = serializers.CharField(
        write_only=True, required=False, allow_blank=True
    )
    shop_name = serializers.CharField(source="assigned_shop.name", read_only=True)
    shop_code = serializers.CharField(source="assigned_shop.shop_code", read_only=True)
    state_name = serializers.CharField(source="state.name", read_only=True)
    district_name = serializers.CharField(source="district.name", read_only=True)
    mandal_name = serializers.CharField(source="mandal.name", read_only=True)
    village_name = serializers.CharField(source="village.name", read_only=True)
    household_code = serializers.CharField(
        source="household.household_code", read_only=True
    )
    member_count = serializers.IntegerField(
        source="household.member_count", read_only=True
    )
    ration_card_number = serializers.SerializerMethodField()
    ration_card_status = serializers.SerializerMethodField()
    ration_card_category = serializers.SerializerMethodField()

    class Meta:
        model = Beneficiary
        fields = [
            "id",
            "beneficiary_code",
            "user",
            "household",
            "household_code",
            "member_count",
            "assigned_shop",
            "shop_name",
            "shop_code",
            "full_name",
            "phone",
            "aadhaar_masked",
            "aadhaar_input",
            "aadhaar_verified",
            "is_eligible",
            "approval_status",
            "state",
            "state_name",
            "district",
            "district_name",
            "mandal",
            "mandal_name",
            "village",
            "village_name",
            "ration_card_number",
            "ration_card_status",
            "ration_card_category",
            "created_at",
        ]
        read_only_fields = [
            "beneficiary_code",
            "aadhaar_masked",
            "approval_status",
            "created_at",
        ]

    def get_ration_card_number(self, obj):
        card = getattr(obj.household, "ration_card", None)
        return card.card_number if card else None

    def get_ration_card_status(self, obj):
        card = getattr(obj.household, "ration_card", None)
        return card.status if card else None

    def get_ration_card_category(self, obj):
        card = getattr(obj.household, "ration_card", None)
        return card.category.code if card else None

    def create(self, validated_data):
        raw_aadhaar = validated_data.pop("aadhaar_input", "")
        masked, digest = prepare_aadhaar_fields(raw_aadhaar)
        validated_data["aadhaar_masked"] = masked
        validated_data["aadhaar_digest"] = digest
        validated_data["beneficiary_code"] = generate_reference_code("BEN")
        return super().create(validated_data)
