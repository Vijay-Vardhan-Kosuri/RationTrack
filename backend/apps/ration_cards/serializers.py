from rest_framework import serializers

from apps.households.serializers import HouseholdSerializer

from .models import RationCard, RationCardCategory, RationCardHistory


class RationCardCategorySerializer(serializers.ModelSerializer):
    state_name = serializers.CharField(source="state.name", read_only=True)

    class Meta:
        model = RationCardCategory
        fields = [
            "id",
            "code",
            "name",
            "description",
            "state",
            "state_name",
            "is_active",
        ]


class RationCardHistorySerializer(serializers.ModelSerializer):
    actor_email = serializers.CharField(source="actor.email", read_only=True)

    class Meta:
        model = RationCardHistory
        fields = [
            "id",
            "action",
            "previous_status",
            "new_status",
            "actor_email",
            "notes",
            "created_at",
        ]


class RationCardSerializer(serializers.ModelSerializer):
    category_code = serializers.CharField(source="category.code", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    household_code = serializers.CharField(
        source="household.household_code", read_only=True
    )
    head_name = serializers.CharField(source="household.head_name", read_only=True)
    member_count = serializers.IntegerField(
        source="household.member_count", read_only=True
    )
    history = RationCardHistorySerializer(many=True, read_only=True)

    class Meta:
        model = RationCard
        fields = [
            "id",
            "card_number",
            "household",
            "household_code",
            "head_name",
            "member_count",
            "category",
            "category_code",
            "category_name",
            "status",
            "issued_date",
            "expiry_date",
            "approved_by",
            "remarks",
            "history",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "status",
            "issued_date",
            "approved_by",
            "created_at",
            "updated_at",
        ]


class DigitalRationCardSerializer(RationCardSerializer):
    household_details = HouseholdSerializer(source="household", read_only=True)

    class Meta(RationCardSerializer.Meta):
        fields = RationCardSerializer.Meta.fields + ["household_details"]
