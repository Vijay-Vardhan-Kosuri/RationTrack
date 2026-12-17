from django.db import models

from apps.common.models import (
    District,
    Mandal,
    SoftDeleteModel,
    State,
    TimeStampedModel,
    Village,
)


class Household(SoftDeleteModel):
    """Normalized household entity representing a family unit."""

    household_code = models.CharField(max_length=40, unique=True, db_index=True)
    head_name = models.CharField(max_length=160)
    address_line = models.CharField(max_length=255)
    pincode = models.CharField(max_length=10, blank=True, default="")
    state = models.ForeignKey(
        State, on_delete=models.PROTECT, related_name="households"
    )
    district = models.ForeignKey(
        District, on_delete=models.PROTECT, related_name="households"
    )
    mandal = models.ForeignKey(
        Mandal, on_delete=models.PROTECT, related_name="households"
    )
    village = models.ForeignKey(
        Village, on_delete=models.PROTECT, related_name="households"
    )
    annual_income = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.household_code} - {self.head_name}"

    @property
    def member_count(self) -> int:
        return self.members.filter(is_active=True).count()


class FamilyMember(TimeStampedModel):
    """Individual family member belonging to a Household."""

    RELATION_CHOICES = [
        ("HEAD", "Head of Household"),
        ("SPOUSE", "Spouse"),
        ("CHILD", "Child"),
        ("PARENT", "Parent"),
        ("OTHER", "Other Dependent"),
    ]

    GENDER_CHOICES = [
        ("M", "Male"),
        ("F", "Female"),
        ("O", "Other"),
    ]

    household = models.ForeignKey(
        Household, on_delete=models.CASCADE, related_name="members"
    )
    full_name = models.CharField(max_length=160)
    relationship = models.CharField(
        max_length=20, choices=RELATION_CHOICES, default="OTHER"
    )
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default="O")
    age = models.PositiveSmallIntegerField()
    aadhaar_masked = models.CharField(
        max_length=24, blank=True, default="XXXX-XXXX-0000"
    )
    aadhaar_digest = models.CharField(
        max_length=64, blank=True, default="", db_index=True
    )
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.full_name} ({self.relationship})"
