from rest_framework import serializers

from apps.common.utils import hash_aadhaar_token, mask_aadhaar

from .models import FamilyMember, Household


class FamilyMemberSerializer(serializers.ModelSerializer):
    aadhaar_input = serializers.CharField(
        write_only=True, required=False, allow_blank=True
    )

    class Meta:
        model = FamilyMember
        fields = [
            "id",
            "household",
            "full_name",
            "relationship",
            "gender",
            "age",
            "aadhaar_masked",
            "aadhaar_input",
            "is_verified",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["aadhaar_masked", "created_at"]

    def create(self, validated_data):
        raw_aadhaar = validated_data.pop("aadhaar_input", "")
        if raw_aadhaar:
            validated_data["aadhaar_masked"] = mask_aadhaar(raw_aadhaar)
            validated_data["aadhaar_digest"] = hash_aadhaar_token(raw_aadhaar)
        return super().create(validated_data)


class HouseholdSerializer(serializers.ModelSerializer):
    members = FamilyMemberSerializer(many=True, read_only=True)
    member_count = serializers.IntegerField(read_only=True)
    state_name = serializers.CharField(source="state.name", read_only=True)
    district_name = serializers.CharField(source="district.name", read_only=True)
    mandal_name = serializers.CharField(source="mandal.name", read_only=True)
    village_name = serializers.CharField(source="village.name", read_only=True)

    class Meta:
        model = Household
        fields = [
            "id",
            "household_code",
            "head_name",
            "address_line",
            "pincode",
            "state",
            "state_name",
            "district",
            "district_name",
            "mandal",
            "mandal_name",
            "village",
            "village_name",
            "annual_income",
            "is_active",
            "member_count",
            "members",
            "created_at",
        ]
