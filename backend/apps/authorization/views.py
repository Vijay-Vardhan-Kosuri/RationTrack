from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import record_audit_log

from .models import Permission, Role, RolePermission, UserRole
from .permissions import HasRoleOrPermission
from .serializers import (
    PermissionSerializer,
    RolePermissionUpdateSerializer,
    RoleSerializer,
    UserRoleSerializer,
)


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    search_fields = ["code", "name"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [HasRoleOrPermission("SUPER_ADMIN", perm_code="roles.manage")]

    @action(detail=True, methods=["post"], url_path="set-permissions")
    def set_permissions(self, request, pk=None):
        role = self.get_object()
        serializer = RolePermissionUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        codes = serializer.validated_data["permission_codes"]
        perms = Permission.objects.filter(code__in=codes)
        RolePermission.objects.filter(role=role).delete()
        RolePermission.objects.bulk_create(
            [RolePermission(role=role, permission=p) for p in perms]
        )
        record_audit_log(
            actor=request.user,
            action="ROLE_PERMISSIONS_UPDATED",
            target_model="Role",
            target_id=str(role.id),
            new_values={"permission_codes": list(perms.values_list("code", flat=True))},
        )
        return Response(RoleSerializer(role).data, status=status.HTTP_200_OK)


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    filterset_fields = ["module"]
    search_fields = ["code", "name", "module"]


class UserRoleViewSet(viewsets.ModelViewSet):
    queryset = UserRole.objects.select_related("user", "role").all()
    serializer_class = UserRoleSerializer
    filterset_fields = ["user", "role", "is_active"]

    def get_permissions(self):
        return [HasRoleOrPermission("SUPER_ADMIN", perm_code="roles.manage")]
