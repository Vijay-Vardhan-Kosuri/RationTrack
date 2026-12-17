from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class LoginHistory(TimeStampedModel):
    """Tracks user login attempts and outcomes."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="login_history",
    )
    email = models.EmailField(db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True, default="")
    succeeded = models.BooleanField(default=True)
    failure_reason = models.CharField(max_length=120, blank=True, default="")

    class Meta:
        ordering = ["-created_at"]


class UserSession(TimeStampedModel):
    """Tracks active JWT sessions for visibility and revocation."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sessions"
    )
    jti = models.CharField(max_length=120, unique=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True, default="")
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField()

    class Meta:
        ordering = ["-created_at"]
