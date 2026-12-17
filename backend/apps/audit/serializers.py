from rest_framework import serializers

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_email",
            "actor_role",
            "action",
            "target_model",
            "target_id",
            "previous_values",
            "new_values",
            "ip_address",
            "reference_id",
            "created_at",
        ]
