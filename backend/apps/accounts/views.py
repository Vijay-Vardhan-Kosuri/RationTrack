from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import record_audit_log
from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import assign_role_to_user, scope_queryset_for_user

from .models import User
from .serializers import (
    UserCreateSerializer,
    UserProfileUpdateSerializer,
    UserSerializer,
)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related("state", "district", "mandal").all()
    filterset_fields = ["role_code", "is_active", "state", "district", "mandal"]
    search_fields = ["email", "username", "full_name", "employee_id", "phone"]
    ordering_fields = ["created_at", "full_name", "role_code"]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ("me", "update_profile"):
            return [permissions.IsAuthenticated()]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "STATE_ADMIN",
                "DISTRICT_OFFICER",
                perm_code="users.manage",
            )
        ]

    def get_queryset(self):
        qs = super().get_queryset()
        return scope_queryset_for_user(qs, self.request.user)

    def perform_create(self, serializer):
        user = serializer.save()
        assign_role_to_user(user, user.role_code, assigned_by=self.request.user)
        record_audit_log(
            actor=self.request.user,
            action="USER_CREATED",
            target_model="User",
            target_id=str(user.id),
            new_values={"email": user.email, "role_code": user.role_code},
        )

    @action(detail=False, methods=["get"])
    def me(self, request):
        return Response(UserSerializer(request.user).data)

    @action(detail=False, methods=["patch"], url_path="me/update")
    def update_profile(self, request):
        serializer = UserProfileUpdateSerializer(
            request.user, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(request.user).data)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        user = self.get_object()
        user.is_active = True
        user.save(update_fields=["is_active", "updated_at"])
        record_audit_log(
            actor=request.user,
            action="USER_ACTIVATED",
            target_model="User",
            target_id=str(user.id),
            new_values={"is_active": True},
        )
        return Response({"status": "activated", "user_id": user.id})

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        user = self.get_object()
        if user.id == request.user.id:
            return Response(
                {"detail": "You cannot deactivate your own account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.is_active = False
        user.save(update_fields=["is_active", "updated_at"])
        record_audit_log(
            actor=request.user,
            action="USER_DEACTIVATED",
            target_model="User",
            target_id=str(user.id),
            new_values={"is_active": False},
        )
        return Response({"status": "deactivated", "user_id": user.id})
