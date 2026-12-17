from rest_framework import serializers

from .models import FairPriceShop


class FairPriceShopSerializer(serializers.ModelSerializer):
    state_name = serializers.CharField(source="state.name", read_only=True)
    district_name = serializers.CharField(source="district.name", read_only=True)
    mandal_name = serializers.CharField(source="mandal.name", read_only=True)
    village_name = serializers.CharField(source="village.name", read_only=True)
    dealer_name = serializers.CharField(source="dealer.full_name", read_only=True)
    inspector_name = serializers.CharField(source="inspector.full_name", read_only=True)

    class Meta:
        model = FairPriceShop
        fields = [
            "id",
            "shop_code",
            "name",
            "state",
            "state_name",
            "district",
            "district_name",
            "mandal",
            "mandal_name",
            "village",
            "village_name",
            "address",
            "dealer",
            "dealer_name",
            "inspector",
            "inspector_name",
            "capacity_mt",
            "status",
            "created_at",
        ]
