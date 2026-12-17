from decimal import Decimal

from django.db import transaction

from apps.audit.services import record_audit_log
from apps.common.exceptions import BusinessRuleViolation, InsufficientStockError
from apps.common.utils import generate_reference_code
from apps.notifications.services import create_notification
from apps.transactions.services import record_transaction

from .models import ShopInventory, StockMovement, WarehouseInventory


@transaction.atomic
def record_warehouse_incoming(
    *,
    warehouse,
    commodity,
    quantity: Decimal,
    batch=None,
    actor=None,
    notes: str = "",
) -> WarehouseInventory:
    if quantity <= 0:
        raise BusinessRuleViolation(
            "Incoming stock quantity must be greater than zero."
        )

    inv, _ = WarehouseInventory.objects.select_for_update().get_or_create(
        warehouse=warehouse,
        commodity=commodity,
        defaults={"quantity_available": Decimal("0.000")},
    )
    before = inv.quantity_available
    inv.quantity_available = before + quantity
    if batch is not None:
        inv.batch = batch
    inv.save(update_fields=["quantity_available", "batch", "updated_at"])

    ref = generate_reference_code("WHIN")
    StockMovement.objects.create(
        reference_number=ref,
        movement_type="INCOMING",
        warehouse=warehouse,
        commodity=commodity,
        batch=batch,
        quantity_delta=quantity,
        balance_before=before,
        balance_after=inv.quantity_available,
        actor=actor,
        notes=notes or "Incoming warehouse stock",
    )
    record_transaction(
        transaction_type="STOCK_RECEIVED",
        actor=actor,
        warehouse=warehouse,
        commodity=commodity,
        quantity=quantity,
        previous_balance=before,
        updated_balance=inv.quantity_available,
        reference_number=ref,
        notes=notes or "Warehouse incoming stock",
    )
    record_audit_log(
        actor=actor,
        action="WAREHOUSE_STOCK_RECEIVED",
        target_model="WarehouseInventory",
        target_id=str(inv.id),
        previous_values={"quantity_available": str(before)},
        new_values={"quantity_available": str(inv.quantity_available)},
        reference_id=ref,
    )
    return inv


@transaction.atomic
def deduct_warehouse_stock(
    *,
    warehouse,
    commodity,
    quantity: Decimal,
    actor=None,
    ref: str = "",
    notes: str = "",
) -> WarehouseInventory:
    if quantity <= 0:
        raise BusinessRuleViolation("Deduction quantity must be positive.")
    inv = (
        WarehouseInventory.objects.select_for_update()
        .filter(warehouse=warehouse, commodity=commodity)
        .first()
    )
    if not inv or inv.quantity_available < quantity:
        raise InsufficientStockError(
            f"Insufficient stock of {commodity.name} at warehouse {warehouse.name}."
        )
    before = inv.quantity_available
    inv.quantity_available = before - quantity
    inv.save(update_fields=["quantity_available", "updated_at"])

    ref_code = ref or generate_reference_code("WHOUT")
    StockMovement.objects.create(
        reference_number=ref_code,
        movement_type="OUTGOING",
        warehouse=warehouse,
        commodity=commodity,
        quantity_delta=-quantity,
        balance_before=before,
        balance_after=inv.quantity_available,
        actor=actor,
        notes=notes or "Warehouse stock dispatch",
    )
    if inv.is_low_stock and warehouse.manager:
        create_notification(
            recipient=warehouse.manager,
            title=f"Low Stock Alert: {commodity.name}",
            message=(
                f"{warehouse.name} is low on {commodity.name} "
                f"({inv.quantity_available} {commodity.unit} remaining)."
            ),
            category="LOW_STOCK",
            reference_id=ref_code,
        )
    return inv


@transaction.atomic
def add_shop_stock(
    *, shop, commodity, quantity: Decimal, actor=None, ref: str = "", notes: str = ""
) -> ShopInventory:
    if quantity <= 0:
        raise BusinessRuleViolation("Incoming shop quantity must be positive.")
    inv, _ = ShopInventory.objects.select_for_update().get_or_create(
        shop=shop,
        commodity=commodity,
        defaults={"quantity_available": Decimal("0.000")},
    )
    before = inv.quantity_available
    inv.quantity_available = before + quantity
    inv.save(update_fields=["quantity_available", "updated_at"])

    ref_code = ref or generate_reference_code("SHIN")
    StockMovement.objects.create(
        reference_number=ref_code,
        movement_type="INCOMING",
        shop=shop,
        commodity=commodity,
        quantity_delta=quantity,
        balance_before=before,
        balance_after=inv.quantity_available,
        actor=actor,
        notes=notes or "Shop stock received",
    )
    return inv


@transaction.atomic
def deduct_shop_stock(
    *, shop, commodity, quantity: Decimal, actor=None, ref: str = "", notes: str = ""
) -> ShopInventory:
    if quantity <= 0:
        raise BusinessRuleViolation("Distribution quantity must be positive.")
    inv = (
        ShopInventory.objects.select_for_update()
        .filter(shop=shop, commodity=commodity)
        .first()
    )
    if not inv or inv.quantity_available < quantity:
        raise InsufficientStockError(
            f"Insufficient stock of {commodity.name} at shop {shop.shop_code}."
        )
    before = inv.quantity_available
    inv.quantity_available = before - quantity
    inv.save(update_fields=["quantity_available", "updated_at"])

    ref_code = ref or generate_reference_code("DIST")
    StockMovement.objects.create(
        reference_number=ref_code,
        movement_type="DISTRIBUTION",
        shop=shop,
        commodity=commodity,
        quantity_delta=-quantity,
        balance_before=before,
        balance_after=inv.quantity_available,
        actor=actor,
        notes=notes or "Ration distributed to beneficiary",
    )
    if inv.is_low_stock and shop.dealer:
        create_notification(
            recipient=shop.dealer,
            title=f"Shop Low Stock: {commodity.name}",
            message=f"Shop {shop.shop_code} has {inv.quantity_available} {commodity.unit} of {commodity.name} left.",
            category="LOW_STOCK",
            reference_id=ref_code,
        )
    return inv
