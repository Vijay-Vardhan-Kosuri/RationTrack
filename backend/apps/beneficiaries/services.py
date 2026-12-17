from django.db import transaction

from apps.audit.services import record_audit_log
from apps.common.exceptions import BusinessRuleViolation, DuplicateOperationError
from apps.common.utils import hash_aadhaar_token, mask_aadhaar
from apps.notifications.services import create_notification

from .models import Beneficiary


def check_duplicate_beneficiary(aadhaar_input: str | None) -> bool:
    if not aadhaar_input:
        return False
    digest = hash_aadhaar_token(aadhaar_input)
    return Beneficiary.objects.filter(aadhaar_digest=digest).exists()


@transaction.atomic
def approve_beneficiary(beneficiary: Beneficiary, *, actor) -> Beneficiary:
    if beneficiary.approval_status == "APPROVED":
        raise BusinessRuleViolation("Beneficiary is already approved.")
    prev = beneficiary.approval_status
    beneficiary.approval_status = "APPROVED"
    beneficiary.is_eligible = True
    beneficiary.approved_by = actor
    beneficiary.save(
        update_fields=["approval_status", "is_eligible", "approved_by", "updated_at"]
    )

    record_audit_log(
        actor=actor,
        action="BENEFICIARY_APPROVED",
        target_model="Beneficiary",
        target_id=str(beneficiary.id),
        previous_values={"approval_status": prev},
        new_values={"approval_status": "APPROVED"},
        reference_id=beneficiary.beneficiary_code,
    )
    if beneficiary.user_id:
        create_notification(
            recipient=beneficiary.user,
            title="Beneficiary Registration Approved",
            message=f"Your beneficiary profile ({beneficiary.beneficiary_code}) has been approved.",
            category="BENEFICIARY",
            reference_id=beneficiary.beneficiary_code,
        )
    return beneficiary


@transaction.atomic
def transfer_beneficiary_shop(
    beneficiary: Beneficiary, *, new_shop, actor
) -> Beneficiary:
    prev_shop_id = beneficiary.assigned_shop_id
    beneficiary.assigned_shop = new_shop
    beneficiary.save(update_fields=["assigned_shop", "updated_at"])
    record_audit_log(
        actor=actor,
        action="BENEFICIARY_SHOP_TRANSFERRED",
        target_model="Beneficiary",
        target_id=str(beneficiary.id),
        previous_values={"assigned_shop_id": prev_shop_id},
        new_values={"assigned_shop_id": new_shop.id},
        reference_id=beneficiary.beneficiary_code,
    )
    return beneficiary


@transaction.atomic
def deactivate_beneficiary(beneficiary: Beneficiary, *, actor) -> Beneficiary:
    prev = beneficiary.approval_status
    beneficiary.approval_status = "DEACTIVATED"
    beneficiary.is_eligible = False
    beneficiary.save(update_fields=["approval_status", "is_eligible", "updated_at"])
    record_audit_log(
        actor=actor,
        action="BENEFICIARY_DEACTIVATED",
        target_model="Beneficiary",
        target_id=str(beneficiary.id),
        previous_values={"approval_status": prev},
        new_values={"approval_status": "DEACTIVATED"},
        reference_id=beneficiary.beneficiary_code,
    )
    return beneficiary


def prepare_aadhaar_fields(raw_aadhaar: str) -> tuple[str, str]:
    if not raw_aadhaar:
        return "XXXX-XXXX-0000", ""
    digest = hash_aadhaar_token(raw_aadhaar)
    if Beneficiary.objects.filter(aadhaar_digest=digest).exists():
        raise DuplicateOperationError(
            "A beneficiary with this Aadhaar verification token already exists."
        )
    return mask_aadhaar(raw_aadhaar), digest
