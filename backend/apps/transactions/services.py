from decimal import Decimal

from apps.common.utils import generate_reference_code

from .models import Transaction


def record_transaction(
    *,
    transaction_type: str,
    actor=None,
    warehouse=None,
    shop=None,
    beneficiary=None,
    commodity=None,
    quantity: Decimal = Decimal("0.000"),
    previous_balance: Decimal = Decimal("0.000"),
    updated_balance: Decimal = Decimal("0.000"),
    reference_number: str | None = None,
    audit_reference: str = "",
    notes: str = "",
) -> Transaction:
    return Transaction.objects.create(
        reference_number=reference_number or generate_reference_code("TXN"),
        transaction_type=transaction_type,
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        warehouse=warehouse,
        shop=shop,
        beneficiary=beneficiary,
        commodity=commodity,
        quantity=quantity,
        previous_balance=previous_balance,
        updated_balance=updated_balance,
        audit_reference=audit_reference,
        notes=notes,
    )
