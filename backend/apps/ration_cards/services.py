from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.audit.services import record_audit_log
from apps.common.exceptions import BusinessRuleViolation

from .models import RationCard, RationCardHistory


@transaction.atomic
def transition_ration_card_status(
    card: RationCard,
    *,
    new_status: str,
    actor,
    remarks: str = "",
) -> RationCard:
    prev = card.status
    valid_transitions = {
        "PENDING": {"APPROVED", "ACTIVE", "REJECTED"},
        "APPROVED": {"ACTIVE", "SUSPENDED", "INACTIVE"},
        "ACTIVE": {"SUSPENDED", "INACTIVE"},
        "SUSPENDED": {"ACTIVE", "INACTIVE"},
        "REJECTED": {"PENDING"},
        "INACTIVE": {"ACTIVE"},
    }
    if new_status not in valid_transitions.get(prev, set()):
        raise BusinessRuleViolation(
            f"Cannot transition ration card from {prev} to {new_status}."
        )

    card.status = new_status
    if new_status in ("APPROVED", "ACTIVE") and not card.issued_date:
        card.issued_date = timezone.now().date()
        card.expiry_date = card.issued_date + timedelta(days=365 * 5)
        card.approved_by = actor
    if remarks:
        card.remarks = remarks
    card.save()

    RationCardHistory.objects.create(
        ration_card=card,
        action=f"STATUS_{new_status}",
        previous_status=prev,
        new_status=new_status,
        actor=actor,
        notes=remarks,
    )
    record_audit_log(
        actor=actor,
        action=f"RATION_CARD_{new_status}",
        target_model="RationCard",
        target_id=str(card.id),
        previous_values={"status": prev},
        new_values={"status": new_status},
        reference_id=card.card_number,
    )
    return card


@transaction.atomic
def renew_ration_card(card: RationCard, *, actor, years: int = 5) -> RationCard:
    base_date = max(card.expiry_date or timezone.now().date(), timezone.now().date())
    prev_expiry = str(card.expiry_date)
    card.expiry_date = base_date + timedelta(days=365 * years)
    card.status = "ACTIVE"
    card.save(update_fields=["expiry_date", "status", "updated_at"])

    RationCardHistory.objects.create(
        ration_card=card,
        action="RENEWED",
        previous_status=card.status,
        new_status="ACTIVE",
        actor=actor,
        notes=f"Renewed for {years} years until {card.expiry_date}",
    )
    record_audit_log(
        actor=actor,
        action="RATION_CARD_RENEWED",
        target_model="RationCard",
        target_id=str(card.id),
        previous_values={"expiry_date": prev_expiry},
        new_values={"expiry_date": str(card.expiry_date)},
        reference_id=card.card_number,
    )
    return card
