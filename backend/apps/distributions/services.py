from decimal import Decimal

from django.db import transaction

from apps.audit.services import record_audit_log
from apps.beneficiaries.models import Beneficiary
from apps.commodities.models import Commodity, CommodityPricing
from apps.common.exceptions import (
    BusinessRuleViolation,
    DuplicateOperationError,
    UnauthorizedScopeError,
)
from apps.common.utils import generate_reference_code
from apps.entitlements.models import EntitlementItem, MonthlyEntitlement
from apps.inventory.services import add_shop_stock, deduct_shop_stock
from apps.notifications.services import create_notification
from apps.transactions.services import record_transaction

from .models import Distribution, DistributionItem


@transaction.atomic
def create_ration_distribution(
    *,
    beneficiary: Beneficiary,
    entitlement: MonthlyEntitlement,
    items_payload: list[dict],
    dealer_user,
    idempotency_key: str | None = None,
    beneficiary_confirmed: bool = True,
) -> Distribution:
    """
    Atomically process a ration distribution:
    1. Validate idempotency key (prevent duplicate transactions)
    2. Validate shop assignment & dealer scope
    3. Verify ration card is ACTIVE and beneficiary is APPROVED
    4. Lock EntitlementItem & ShopInventory rows with select_for_update()
    5. Deduct shop inventory & update claimed entitlement quantities
    6. Record Distribution, DistributionItems, Transaction ledger, AuditLog, and Notification
    """
    if (
        idempotency_key
        and Distribution.objects.filter(idempotency_key=idempotency_key).exists()
    ):
        raise DuplicateOperationError("Duplicate distribution request detected.")

    if not items_payload:
        raise BusinessRuleViolation(
            "At least one commodity item is required for distribution."
        )

    if beneficiary.approval_status != "APPROVED" or not beneficiary.is_eligible:
        raise BusinessRuleViolation(
            "Beneficiary is not approved or eligible for ration distribution."
        )

    card = getattr(beneficiary.household, "ration_card", None)
    if not card or card.status != "ACTIVE":
        raise BusinessRuleViolation("Beneficiary does not have an ACTIVE ration card.")

    shop = beneficiary.assigned_shop
    if not shop or shop.status != "ACTIVE":
        raise BusinessRuleViolation(
            "Beneficiary is not assigned to an ACTIVE Fair Price Shop."
        )

    if dealer_user.role_code == "SHOP_DEALER" and shop.dealer_id != dealer_user.id:
        raise UnauthorizedScopeError(
            "Dealer is not authorized to distribute for another shop's beneficiary."
        )

    if entitlement.beneficiary_id != beneficiary.id:
        raise BusinessRuleViolation(
            "Entitlement does not belong to the selected beneficiary."
        )

    tx_ref = generate_reference_code("DIST")
    distribution = Distribution.objects.create(
        transaction_reference=tx_ref,
        idempotency_key=idempotency_key,
        shop=shop,
        beneficiary=beneficiary,
        entitlement=entitlement,
        dealer=dealer_user,
        beneficiary_confirmed=beneficiary_confirmed,
        total_amount=Decimal("0.00"),
    )

    total_amount = Decimal("0.00")
    for entry in items_payload:
        commodity = Commodity.objects.get(pk=entry["commodity"])
        qty = Decimal(str(entry["quantity"]))
        if qty <= 0:
            raise BusinessRuleViolation(
                f"Quantity for {commodity.name} must be greater than zero."
            )

        ent_item = (
            EntitlementItem.objects.select_for_update()
            .filter(entitlement=entitlement, commodity=commodity)
            .first()
        )
        if not ent_item:
            raise BusinessRuleViolation(
                f"No entitlement found for {commodity.name} in {entitlement.period_month}."
            )
        if ent_item.remaining_quantity < qty:
            raise BusinessRuleViolation(
                f"Requested {qty} {commodity.unit} of {commodity.name} "
                f"exceeds remaining entitlement ({ent_item.remaining_quantity})."
            )

        shop_inv = deduct_shop_stock(
            shop=shop,
            commodity=commodity,
            quantity=qty,
            actor=dealer_user,
            ref=tx_ref,
            notes=f"Distributed to {beneficiary.beneficiary_code}",
        )

        ent_item.claimed_quantity = ent_item.claimed_quantity + qty
        ent_item.save(update_fields=["claimed_quantity", "updated_at"])

        pricing = (
            CommodityPricing.objects.filter(
                commodity=commodity,
                card_category_code=card.category.code,
                is_active=True,
            )
            .order_by("-effective_from")
            .first()
        )
        unit_price = (
            pricing.subsidized_price if pricing else commodity.base_price_per_unit
        )
        line_total = (unit_price * qty).quantize(Decimal("0.01"))
        total_amount += line_total

        DistributionItem.objects.create(
            distribution=distribution,
            commodity=commodity,
            quantity_distributed=qty,
            unit_price=unit_price,
            line_total=line_total,
        )

        record_transaction(
            transaction_type="RATION_DISTRIBUTED",
            actor=dealer_user,
            shop=shop,
            beneficiary=beneficiary,
            commodity=commodity,
            quantity=qty,
            previous_balance=shop_inv.quantity_available + qty,
            updated_balance=shop_inv.quantity_available,
            reference_number=f"{tx_ref}-{commodity.code}",
            audit_reference=tx_ref,
            notes=f"Distribution {tx_ref} to {beneficiary.beneficiary_code}",
        )

    distribution.total_amount = total_amount
    distribution.save(update_fields=["total_amount", "updated_at"])

    # Update MonthlyEntitlement status (PARTIALLY_CLAIMED vs CLAIMED)
    all_items = list(entitlement.items.all())
    if all(item.remaining_quantity == Decimal("0.000") for item in all_items):
        entitlement.status = "CLAIMED"
    else:
        entitlement.status = "PARTIALLY_CLAIMED"
    entitlement.save(update_fields=["status", "updated_at"])

    record_audit_log(
        actor=dealer_user,
        action="RATION_DISTRIBUTED",
        target_model="Distribution",
        target_id=str(distribution.id),
        new_values={
            "transaction_reference": tx_ref,
            "beneficiary": beneficiary.beneficiary_code,
            "total_amount": str(total_amount),
        },
        reference_id=tx_ref,
    )
    if beneficiary.user_id:
        create_notification(
            recipient=beneficiary.user,
            title="Ration Distribution Receipt",
            message=f"Ration distributed under reference {tx_ref}. Total payable: INR {total_amount}.",
            category="DISTRIBUTION",
            reference_id=tx_ref,
        )
    return distribution


@transaction.atomic
def cancel_distribution(
    distribution: Distribution, *, actor, reason: str
) -> Distribution:
    dist = Distribution.objects.select_for_update().get(pk=distribution.pk)
    if dist.status == "CANCELLED":
        raise BusinessRuleViolation("Distribution is already cancelled.")

    for item in dist.items.select_related("commodity").all():
        shop_inv = add_shop_stock(
            shop=dist.shop,
            commodity=item.commodity,
            quantity=item.quantity_distributed,
            actor=actor,
            ref=dist.transaction_reference,
            notes=f"Reversal of {dist.transaction_reference}: {reason}",
        )
        ent_item = (
            EntitlementItem.objects.select_for_update()
            .filter(entitlement=dist.entitlement, commodity=item.commodity)
            .first()
        )
        if ent_item:
            ent_item.claimed_quantity = max(
                Decimal("0.000"), ent_item.claimed_quantity - item.quantity_distributed
            )
            ent_item.save(update_fields=["claimed_quantity", "updated_at"])

        record_transaction(
            transaction_type="DISTRIBUTION_REVERSED",
            actor=actor,
            shop=dist.shop,
            beneficiary=dist.beneficiary,
            commodity=item.commodity,
            quantity=item.quantity_distributed,
            previous_balance=shop_inv.quantity_available - item.quantity_distributed,
            updated_balance=shop_inv.quantity_available,
            reference_number=generate_reference_code("REV"),
            audit_reference=dist.transaction_reference,
            notes=f"Reversed {dist.transaction_reference}: {reason}",
        )

    dist.status = "CANCELLED"
    dist.cancelled_by = actor
    dist.cancellation_reason = reason
    dist.save(
        update_fields=["status", "cancelled_by", "cancellation_reason", "updated_at"]
    )

    dist.entitlement.status = "PARTIALLY_CLAIMED"
    dist.entitlement.save(update_fields=["status", "updated_at"])

    record_audit_log(
        actor=actor,
        action="DISTRIBUTION_CANCELLED",
        target_model="Distribution",
        target_id=str(dist.id),
        new_values={"status": "CANCELLED", "reason": reason},
        reference_id=dist.transaction_reference,
    )
    return dist
