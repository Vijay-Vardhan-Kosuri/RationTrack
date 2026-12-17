from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models

from apps.common.models import District, Mandal, State, TimeStampedModel


class UserManager(BaseUserManager):
    def create_user(self, email: str, password: str = None, **extra_fields):
        if not email:
            raise ValueError("Users must have an email address")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("role_code", "SUPER_ADMIN")
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel):
    """Custom RationTrack user with organizational scope and role assignment."""

    ROLE_CHOICES = [
        ("SUPER_ADMIN", "Super Admin"),
        ("STATE_ADMIN", "State Administrator"),
        ("DISTRICT_OFFICER", "District Supply Officer"),
        ("MANDAL_OFFICER", "Mandal/Taluk Supply Officer"),
        ("WAREHOUSE_MANAGER", "Warehouse Manager"),
        ("SHOP_DEALER", "Fair Price Shop Dealer"),
        ("PDS_INSPECTOR", "PDS Inspector"),
        ("BENEFICIARY", "Beneficiary"),
    ]

    email = models.EmailField(unique=True, db_index=True)
    username = models.CharField(max_length=80, unique=True, db_index=True)
    full_name = models.CharField(max_length=160)
    phone = models.CharField(max_length=20, blank=True, default="")
    employee_id = models.CharField(max_length=40, blank=True, default="")
    role_code = models.CharField(
        max_length=32, choices=ROLE_CHOICES, default="BENEFICIARY", db_index=True
    )

    # Organizational scope
    state = models.ForeignKey(
        State, null=True, blank=True, on_delete=models.SET_NULL, related_name="users"
    )
    district = models.ForeignKey(
        District, null=True, blank=True, on_delete=models.SET_NULL, related_name="users"
    )
    mandal = models.ForeignKey(
        Mandal, null=True, blank=True, on_delete=models.SET_NULL, related_name="users"
    )

    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username", "full_name"]

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} ({self.role_code})"

    @property
    def is_super_admin(self) -> bool:
        return self.is_superuser or self.role_code == "SUPER_ADMIN"

    def get_all_permission_codes(self) -> set[str]:
        if self.is_super_admin:
            return {"*"}
        from apps.authorization.models import RolePermission, UserRole

        role_ids = list(
            UserRole.objects.filter(user=self, is_active=True).values_list(
                "role_id", flat=True
            )
        )
        codes = set(
            RolePermission.objects.filter(role_id__in=role_ids).values_list(
                "permission__code", flat=True
            )
        )
        # Also include permissions of the user's primary role_code
        codes.update(
            RolePermission.objects.filter(role__code=self.role_code).values_list(
                "permission__code", flat=True
            )
        )
        return codes

    def has_perm_code(self, code: str) -> bool:
        perms = self.get_all_permission_codes()
        return "*" in perms or code in perms
