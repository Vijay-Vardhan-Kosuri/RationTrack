from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class AuditLog(TimeStampedModel):
    """Immutable audit log entry for sensitive operations."""

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="audit_logs",
    )
    actor_email = models.EmailField(blank=True, default="")
    actor_role = models.CharField(max_length=40, blank=True, default="")
    action = models.CharField(max_length=80, db_index=True)
    target_model = models.CharField(max_length=80, db_index=True)
    target_id = models.CharField(max_length=80, db_index=True)
    previous_values = models.JSONField(default=dict, blank=True)
    new_values = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    reference_id = models.CharField(
        max_length=80, blank=True, default="", db_index=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} on {self.target_model}#{self.target_id}"
