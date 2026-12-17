from datetime import date
from decimal import Decimal

from django.db import transaction
from django.db.models import Q

from apps.audit.services import record_audit_log
from apps.beneficiaries.models import Beneficiary
from apps.common.exceptions import BusinessRuleViolation
from apps.common.utils import generate_reference_code
from apps.notifications.services import create_notification
from apps.transactions.services import record_transaction

from .models import EntitlementItem, EntitlementScheme, MonthlyEntitlement


@transaction.atomic
def generate_monthly_entitlements(
    *, period_month: str, actor, district_id: int | None = None
) -> dict:
    """
    Generate monthly entitlements for all approved, eligible beneficiaries with active ration cards.
    Uses configurable EntitlementScheme and EntitlementRule records.
    """
    try:
        year, month = map(int, period_month.split("-"))
        ref_date = date(year, month, 1)
    except Exception:
        raise BusinessRuleViolation("period_month must be in YYYY-MM format.")

    qs = Beneficiary.objects.select_related(
        "household",
        "household__ration_card",
        "household__ration_card__category",
        "state",
    ).filter(
        approval_status="APPROVED",
        is_eligible=True,
        household__ration_card__status="ACTIVE",
    )
    if district_id:
        qs = qs.filter(district_id=district_id)

    created_count = 0
    skipped_count = 0

    for ben in qs:
        if MonthlyEntitlement.objects.filter(
            beneficiary=ben, period_month=period_month
        ).exists():
            skipped_count += 1
            continue

        category = ben.household.ration_card.category
        scheme = (
            EntitlementScheme.objects.filter(
                card_category=category,
                is_active=True,
                effective_from__lte=ref_date,
            )
            .filter(Q(state=ben.state) | Q(state__isnull=True))
            .filter(Q(effective_to__isnull=True) | Q(effective_to__gte=ref_date))
            .order_by("-state_id", "-effective_from")
            .first()
        )
        if not scheme:
            skipped_count += 1
            continue

        rules = scheme.rules.select_related("commodity").filter(is_active=True)
        if not rules.exists():
            skipped_count += 1
            continue

        entitlement = MonthlyEntitlement.objects.create(
            beneficiary=ben,
            scheme=scheme,
            period_month=period_month,
            status="APPROVED",
            generated_by=actor,
        )
        member_count = max(1, ben.household.member_count)
        for rule in rules:
            qty = (
                rule.quantity * member_count
                if rule.calculation_mode == "PER_MEMBER"
                else rule.quantity
            )
            if rule.max_cap_quantity is not None:
                qty = min(qty, rule.max_cap_quantity)
            EntitlementItem.objects.create(
                entitlement=entitlement,
                commodity=rule.commodity,
                entitled_quantity=qty,
                claimed_quantity=Decimal("0.000"),
            )

        created_count += 1
        if ben.user_id:
            create_notification(
                recipient=ben.user,
                title=f"Monthly Entitlement Ready ({period_month})",
                message=f"Your ration entitlement for {period_month} has been generated under {scheme.name}.",
                category="ENTITLEMENT",
                reference_id=period_month,
            )

    ref = generate_reference_code("ENT")
    record_transaction(
        transaction_type="ENTITLEMENT_GENERATED",
        actor=actor,
        quantity=Decimal(created_count),
        reference_number=ref,
        notes=f"Generated {created_count} entitlements for {period_month}",
    )
    record_audit_log(
        actor=actor,
        action="MONTHLY_ENTITLEMENTS_GENERATED",
        target_model="MonthlyEntitlement",
        target_id=period_month,
        new_values={"created": created_count, "skipped": skipped_count},
        reference_id=ref,
    )
    return {
        "period_month": period_month,
        "created": created_count,
        "skipped": skipped_count,
    }
