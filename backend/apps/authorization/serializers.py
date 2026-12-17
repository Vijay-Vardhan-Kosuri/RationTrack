from rest_framework import serializers

from .models import Permission, Role, RolePermission, UserRole


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = [
            "id",
            "code",
            "name",
            "description",
            "hierarchy_level",
            "is_system",
            "permissions",
        ]

    def get_permissions(self, obj):
        return list(
            RolePermission.objects.filter(role=obj).values_list(
                "permission__code", flat=True
            )
        )


class RolePermissionUpdateSerializer(serializers.Serializer):
    permission_codes = serializers.ListField(
        child=serializers.CharField(), allow_empty=True
    )


class UserRoleSerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(source="role.code", read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)

    class Meta:
        model = UserRole
        fields = [
            "id",
            "user",
            "role",
            "role_code",
            "role_name",
            "is_active",
            "created_at",
        ]
