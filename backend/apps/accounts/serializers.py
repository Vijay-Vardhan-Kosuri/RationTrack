from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    state_name = serializers.CharField(source="state.name", read_only=True)
    district_name = serializers.CharField(source="district.name", read_only=True)
    mandal_name = serializers.CharField(source="mandal.name", read_only=True)
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "full_name",
            "phone",
            "employee_id",
            "role_code",
            "state",
            "state_name",
            "district",
            "district_name",
            "mandal",
            "mandal_name",
            "is_active",
            "last_login",
            "created_at",
            "permissions",
        ]
        read_only_fields = ["id", "last_login", "created_at", "permissions"]

    def get_permissions(self, obj):
        return sorted(list(obj.get_all_permission_codes()))


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "full_name",
            "phone",
            "employee_id",
            "role_code",
            "state",
            "district",
            "mandal",
            "is_active",
            "password",
        ]

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["full_name", "phone"]
