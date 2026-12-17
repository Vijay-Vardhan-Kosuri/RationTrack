from rest_framework import serializers

from .models import District, Mandal, State, SystemConfiguration, Village


class StateSerializer(serializers.ModelSerializer):
    class Meta:
        model = State
        fields = ["id", "name", "code", "is_active", "created_at"]


class DistrictSerializer(serializers.ModelSerializer):
    state_name = serializers.CharField(source="state.name", read_only=True)

    class Meta:
        model = District
        fields = [
            "id",
            "state",
            "state_name",
            "name",
            "code",
            "is_active",
            "created_at",
        ]


class MandalSerializer(serializers.ModelSerializer):
    district_name = serializers.CharField(source="district.name", read_only=True)
    state_id = serializers.IntegerField(source="district.state_id", read_only=True)

    class Meta:
        model = Mandal
        fields = [
            "id",
            "district",
            "district_name",
            "state_id",
            "name",
            "code",
            "is_active",
            "created_at",
        ]


class VillageSerializer(serializers.ModelSerializer):
    mandal_name = serializers.CharField(source="mandal.name", read_only=True)
    district_id = serializers.IntegerField(source="mandal.district_id", read_only=True)

    class Meta:
        model = Village
        fields = [
            "id",
            "mandal",
            "mandal_name",
            "district_id",
            "name",
            "code",
            "pincode",
            "is_active",
            "created_at",
        ]


class SystemConfigurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemConfiguration
        fields = ["id", "key", "value", "description", "is_public", "updated_at"]
