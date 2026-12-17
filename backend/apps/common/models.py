from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    """Abstract base model with created_at and updated_at timestamps."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SoftDeleteQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)


class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).filter(is_deleted=False)


class SoftDeleteModel(TimeStampedModel):
    """Abstract base model supporting soft deletion."""

    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])


class State(TimeStampedModel):
    """Administrative State in the Public Distribution System."""

    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=16, unique=True, db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class District(TimeStampedModel):
    """Administrative District belonging to a State."""

    state = models.ForeignKey(State, on_delete=models.PROTECT, related_name="districts")
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=24, unique=True, db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        unique_together = ("state", "name")

    def __str__(self):
        return f"{self.name}, {self.state.code}"


class Mandal(TimeStampedModel):
    """Mandal / Taluk subdivision belonging to a District."""

    district = models.ForeignKey(
        District, on_delete=models.PROTECT, related_name="mandals"
    )
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=24, unique=True, db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        unique_together = ("district", "name")

    def __str__(self):
        return f"{self.name} ({self.district.name})"


class Village(TimeStampedModel):
    """Village / Ward belonging to a Mandal."""

    mandal = models.ForeignKey(
        Mandal, on_delete=models.PROTECT, related_name="villages"
    )
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=24, unique=True, db_index=True)
    pincode = models.CharField(max_length=10, blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        unique_together = ("mandal", "name")

    def __str__(self):
        return f"{self.name} ({self.mandal.name})"


class SystemConfiguration(TimeStampedModel):
    """Key-value application configuration managed by Super Admin."""

    key = models.CharField(max_length=100, unique=True, db_index=True)
    value = models.TextField()
    description = models.TextField(blank=True, default="")
    is_public = models.BooleanField(default=False)

    class Meta:
        ordering = ["key"]

    def __str__(self):
        return self.key
