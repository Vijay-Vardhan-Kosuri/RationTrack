from decimal import Decimal

from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import scope_queryset_for_user

from .models import StockRequest
from .serializers import StockRequestSerializer
from .services import (
    approve_stock_request,
    confirm_receipt,
    dispatch_stock_request,
    reject_or_cancel_stock_request,
)


class StockRequestViewSet(viewsets.ModelViewSet):
    queryset = StockRequest.objects.select_related(
        "warehouse",
        "shop",
        "commodity",
        "requested_by",
        "approved_by",
        "allocation",
        "allocation__transfer",
    ).all()
    serializer_class = StockRequestSerializer
    filterset_fields = ["status", "warehouse", "shop", "commodity"]
    search_fields = [
        "request_number",
        "shop__shop_code",
        "warehouse__name",
        "commodity__name",
    ]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role_code == "SHOP_DEALER":
            return qs.filter(shop__dealer=user)
        if user.role_code == "WAREHOUSE_MANAGER":
            return qs.filter(warehouse__manager=user)
        return scope_queryset_for_user(
            qs,
            user,
            state_field="shop__state",
            district_field="shop__district",
            mandal_field="shop__mandal",
        )

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        if self.action in ("approve", "reject"):
            return [
                HasRoleOrPermission(
                    "SUPER_ADMIN",
                    "STATE_ADMIN",
                    "DISTRICT_OFFICER",
                    perm_code="allocations.approve",
                )
            ]
        if self.action == "dispatch_stock":
            return [
                HasRoleOrPermission(
                    "SUPER_ADMIN",
                    "DISTRICT_OFFICER",
                    "WAREHOUSE_MANAGER",
                    perm_code="warehouses.manage",
                )
            ]
        if self.action == "confirm_receipt":
            return [
                HasRoleOrPermission(
                    "SUPER_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER", "SHOP_DEALER"
                )
            ]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "DISTRICT_OFFICER",
                "MANDAL_OFFICER",
                "WAREHOUSE_MANAGER",
                "SHOP_DEALER",
                perm_code="allocations.request",
            )
        ]

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        req = self.get_object()
        qty_raw = request.data.get("approved_quantity")
        qty = Decimal(str(qty_raw)) if qty_raw is not None else None
        updated = approve_stock_request(
            req,
            actor=request.user,
            approved_quantity=qty,
            remarks=request.data.get("remarks", ""),
        )
        return Response(StockRequestSerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="dispatch")
    def dispatch_stock(self, request, pk=None):
        req = self.get_object()
        dispatch_stock_request(
            req,
            actor=request.user,
            vehicle_number=request.data.get("vehicle_number", ""),
            notes=request.data.get("notes", ""),
        )
        return Response(StockRequestSerializer(req).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="confirm-receipt")
    def confirm_receipt(self, request, pk=None):
        req = self.get_object()
        confirm_receipt(req, actor=request.user, notes=request.data.get("notes", ""))
        req.refresh_from_db()
        return Response(StockRequestSerializer(req).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        req = self.get_object()
        updated = reject_or_cancel_stock_request(
            req,
            actor=request.user,
            new_status="REJECTED",
            remarks=request.data.get("remarks", "Rejected"),
        )
        return Response(StockRequestSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        req = self.get_object()
        updated = reject_or_cancel_stock_request(
            req,
            actor=request.user,
            new_status="CANCELLED",
            remarks=request.data.get("remarks", "Cancelled"),
        )
        return Response(StockRequestSerializer(updated).data)
