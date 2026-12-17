from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.audit.services import record_audit_log
from apps.common.exceptions import BusinessRuleViolation
from apps.common.utils import generate_reference_code
from apps.inventory.services import add_shop_stock, deduct_warehouse_stock
from apps.notifications.services import create_notification
from apps.transactions.services import record_transaction

from .models import StockAllocation, StockRequest, StockTransfer


@transaction.atomic
def approve_stock_request(
    stock_request: StockRequest,
    *,
    actor,
    approved_quantity: Decimal | None = None,
    remarks: str = "",
) -> StockRequest:
    req = StockRequest.objects.select_for_update().get(pk=stock_request.pk)
    if req.status != "PENDING":
        raise BusinessRuleViolation(
            f"Only PENDING requests can be approved (current: {req.status})."
        )
    qty = approved_quantity if approved_quantity is not None else req.requested_quantity
    if qty <= 0:
        raise BusinessRuleViolation("Approved quantity must be positive.")

    req.approved_quantity = qty
    req.status = "APPROVED"
    req.approved_by = actor
    if remarks:
        req.remarks = remarks
    req.save()

    alloc = StockAllocation.objects.create(
        stock_request=req,
        allocation_number=generate_reference_code("ALLOC"),
        allocated_quantity=qty,
        allocated_by=actor,
    )
    record_transaction(
        transaction_type="STOCK_ALLOCATED",
        actor=actor,
        warehouse=req.warehouse,
        shop=req.shop,
        commodity=req.commodity,
        quantity=qty,
        reference_number=alloc.allocation_number,
        notes=f"Approved stock request {req.request_number}",
    )
    record_audit_log(
        actor=actor,
        action="STOCK_REQUEST_APPROVED",
        target_model="StockRequest",
        target_id=str(req.id),
        new_values={
            "approved_quantity": str(qty),
            "allocation_number": alloc.allocation_number,
        },
        reference_id=req.request_number,
    )
    if req.shop.dealer:
        create_notification(
            recipient=req.shop.dealer,
            title="Stock Allocation Approved",
            message=(
                f"Request {req.request_number} for {qty} {req.commodity.unit} "
                f"of {req.commodity.name} was approved."
            ),
            category="ALLOCATION",
            reference_id=req.request_number,
        )
    return req


@transaction.atomic
def dispatch_stock_request(
    stock_request: StockRequest, *, actor, vehicle_number: str = "", notes: str = ""
) -> StockTransfer:
    req = StockRequest.objects.select_for_update().get(pk=stock_request.pk)
    if req.status != "APPROVED":
        raise BusinessRuleViolation(
            f"Only APPROVED requests can be dispatched (current: {req.status})."
        )
    alloc = req.allocation
    deduct_warehouse_stock(
        warehouse=req.warehouse,
        commodity=req.commodity,
        quantity=alloc.allocated_quantity,
        actor=actor,
        ref=alloc.allocation_number,
        notes=f"Dispatched to {req.shop.shop_code}",
    )
    transfer = StockTransfer.objects.create(
        transfer_number=generate_reference_code("TRF"),
        allocation=alloc,
        status="DISPATCHED",
        dispatched_by=actor,
        vehicle_number=vehicle_number,
        notes=notes,
    )
    req.status = "DISPATCHED"
    req.save(update_fields=["status", "updated_at"])

    record_transaction(
        transaction_type="STOCK_TRANSFERRED",
        actor=actor,
        warehouse=req.warehouse,
        shop=req.shop,
        commodity=req.commodity,
        quantity=alloc.allocated_quantity,
        reference_number=transfer.transfer_number,
        notes=f"Dispatched from {req.warehouse.code} to {req.shop.shop_code}",
    )
    record_audit_log(
        actor=actor,
        action="STOCK_DISPATCHED",
        target_model="StockTransfer",
        target_id=str(transfer.id),
        new_values={
            "transfer_number": transfer.transfer_number,
            "quantity": str(alloc.allocated_quantity),
        },
        reference_id=transfer.transfer_number,
    )
    return transfer


@transaction.atomic
def confirm_receipt(
    stock_request: StockRequest, *, actor, notes: str = ""
) -> StockTransfer:
    req = StockRequest.objects.select_for_update().get(pk=stock_request.pk)
    if req.status != "DISPATCHED":
        raise BusinessRuleViolation(
            f"Only DISPATCHED requests can be confirmed (current: {req.status})."
        )
    alloc = req.allocation
    transfer = StockTransfer.objects.select_for_update().get(allocation=alloc)

    shop_inv = add_shop_stock(
        shop=req.shop,
        commodity=req.commodity,
        quantity=alloc.allocated_quantity,
        actor=actor,
        ref=transfer.transfer_number,
        notes=notes or f"Confirmed receipt from {req.warehouse.code}",
    )
    transfer.status = "RECEIVED"
    transfer.received_at = timezone.now()
    transfer.received_by = actor
    if notes:
        transfer.notes = notes
    transfer.save()

    req.status = "RECEIVED"
    req.save(update_fields=["status", "updated_at"])

    record_transaction(
        transaction_type="STOCK_RECEIVED",
        actor=actor,
        warehouse=req.warehouse,
        shop=req.shop,
        commodity=req.commodity,
        quantity=alloc.allocated_quantity,
        updated_balance=shop_inv.quantity_available,
        reference_number=generate_reference_code("RCV"),
        notes=f"Shop {req.shop.shop_code} confirmed receipt of {transfer.transfer_number}",
    )
    record_audit_log(
        actor=actor,
        action="STOCK_RECEIPT_CONFIRMED",
        target_model="StockTransfer",
        target_id=str(transfer.id),
        new_values={
            "status": "RECEIVED",
            "shop_balance": str(shop_inv.quantity_available),
        },
        reference_id=transfer.transfer_number,
    )
    return transfer


@transaction.atomic
def reject_or_cancel_stock_request(
    stock_request: StockRequest, *, actor, new_status: str, remarks: str = ""
) -> StockRequest:
    req = StockRequest.objects.select_for_update().get(pk=stock_request.pk)
    if req.status not in ("PENDING", "APPROVED"):
        raise BusinessRuleViolation(
            f"Cannot {new_status.lower()} request in {req.status} state."
        )
    prev = req.status
    req.status = new_status
    if remarks:
        req.remarks = remarks
    req.save(update_fields=["status", "remarks", "updated_at"])
    record_audit_log(
        actor=actor,
        action=f"STOCK_REQUEST_{new_status}",
        target_model="StockRequest",
        target_id=str(req.id),
        previous_values={"status": prev},
        new_values={"status": new_status},
        reference_id=req.request_number,
    )
    return req
