from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Role(TimeStampedModel):
    """System role definition (e.g., SUPER_ADMIN, DISTRICT_OFFICER)."""

    code = models.CharField(max_length=40, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True, default="")
    hierarchy_level = models.PositiveSmallIntegerField(default=10)
    is_system = models.BooleanField(default=True)

    class Meta:
        ordering = ["hierarchy_level", "name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class Permission(TimeStampedModel):
    """Granular permission code (e.g., beneficiaries.approve, distributions.create)."""

    code = models.CharField(max_length=80, unique=True, db_index=True)
    name = models.CharField(max_length=140)
    module = models.CharField(max_length=60, db_index=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["module", "code"]

    def __str__(self):
        return self.code


class RolePermission(TimeStampedModel):
    """Many-to-many mapping between Role and Permission."""

    role = models.ForeignKey(
        Role, on_delete=models.CASCADE, related_name="role_permissions"
    )
    permission = models.ForeignKey(
        Permission, on_delete=models.CASCADE, related_name="permission_roles"
    )

    class Meta:
        unique_together = ("role", "permission")

    def __str__(self):
        return f"{self.role.code} -> {self.permission.code}"


class UserRole(TimeStampedModel):
    """Explicit role assignment to a user with audit metadata."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_roles"
    )
    role = models.ForeignKey(
        Role, on_delete=models.CASCADE, related_name="assigned_users"
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="granted_roles",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("user", "role")

    def __str__(self):
        return f"{self.user.email} -> {self.role.code}"
