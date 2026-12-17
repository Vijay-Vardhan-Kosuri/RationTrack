from rest_framework import viewsets

from apps.authorization.permissions import HasRoleOrPermission

from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [
        HasRoleOrPermission(
            "SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", perm_code="audit.view"
        )
    ]
    filterset_fields = ["action", "target_model", "actor_role"]
    search_fields = [
        "actor_email",
        "action",
        "target_model",
        "target_id",
        "reference_id",
    ]
    ordering_fields = ["created_at", "action"]
