from django.conf import settings
from django.db import models

from apps.common.models import District, Mandal, SoftDeleteModel, State, Village
from apps.households.models import Household
from apps.ration_shops.models import FairPriceShop


class Beneficiary(SoftDeleteModel):
    """Registered PDS beneficiary linked to a Household and Fair Price Shop."""

    APPROVAL_STATUS_CHOICES = [
        ("PENDING", "Pending Approval"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
        ("DEACTIVATED", "Deactivated"),
    ]

    beneficiary_code = models.CharField(max_length=40, unique=True, db_index=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="beneficiary_profile",
    )
    household = models.OneToOneField(
        Household, on_delete=models.PROTECT, related_name="beneficiary"
    )
    assigned_shop = models.ForeignKey(
        FairPriceShop,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="beneficiaries",
    )
    full_name = models.CharField(max_length=160)
    phone = models.CharField(max_length=20, blank=True, default="")
    aadhaar_masked = models.CharField(max_length=24, default="XXXX-XXXX-0000")
    aadhaar_digest = models.CharField(
        max_length=64, blank=True, default="", db_index=True
    )
    aadhaar_verified = models.BooleanField(default=False)
    is_eligible = models.BooleanField(default=True)
    approval_status = models.CharField(
        max_length=20, choices=APPROVAL_STATUS_CHOICES, default="PENDING", db_index=True
    )

    state = models.ForeignKey(
        State, on_delete=models.PROTECT, related_name="beneficiaries"
    )
    district = models.ForeignKey(
        District, on_delete=models.PROTECT, related_name="beneficiaries"
    )
    mandal = models.ForeignKey(
        Mandal, on_delete=models.PROTECT, related_name="beneficiaries"
    )
    village = models.ForeignKey(
        Village, on_delete=models.PROTECT, related_name="beneficiaries"
    )

    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_beneficiaries",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Beneficiaries"

    def __str__(self):
        return f"{self.beneficiary_code} - {self.full_name}"
