from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import record_audit_log
from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import scope_queryset_for_user
from apps.ration_shops.models import FairPriceShop

from .models import Beneficiary
from .serializers import BeneficiarySerializer
from .services import (
    approve_beneficiary,
    deactivate_beneficiary,
    transfer_beneficiary_shop,
)


class BeneficiaryViewSet(viewsets.ModelViewSet):
    queryset = Beneficiary.objects.select_related(
        "household", "assigned_shop", "state", "district", "mandal", "village"
    ).all()
    serializer_class = BeneficiarySerializer
    filterset_fields = [
        "approval_status",
        "is_eligible",
        "aadhaar_verified",
        "assigned_shop",
        "state",
        "district",
        "mandal",
        "village",
    ]
    search_fields = [
        "beneficiary_code",
        "full_name",
        "phone",
        "household__household_code",
    ]
    ordering_fields = ["created_at", "full_name", "beneficiary_code"]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role_code == "BENEFICIARY":
            return qs.filter(user=user)
        if user.role_code == "SHOP_DEALER":
            return qs.filter(assigned_shop__dealer=user)
        return scope_queryset_for_user(qs, user)

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        if self.action == "approve":
            return [
                HasRoleOrPermission(
                    "SUPER_ADMIN",
                    "STATE_ADMIN",
                    "DISTRICT_OFFICER",
                    "MANDAL_OFFICER",
                    perm_code="beneficiaries.approve",
                )
            ]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "STATE_ADMIN",
                "DISTRICT_OFFICER",
                "MANDAL_OFFICER",
                perm_code="beneficiaries.create",
            )
        ]

    def perform_create(self, serializer):
        beneficiary = serializer.save()
        record_audit_log(
            actor=self.request.user,
            action="BENEFICIARY_REGISTERED",
            target_model="Beneficiary",
            target_id=str(beneficiary.id),
            new_values={"beneficiary_code": beneficiary.beneficiary_code},
            reference_id=beneficiary.beneficiary_code,
        )

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        beneficiary = self.get_object()
        updated = approve_beneficiary(beneficiary, actor=request.user)
        return Response(BeneficiarySerializer(updated).data)

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        beneficiary = self.get_object()
        updated = deactivate_beneficiary(beneficiary, actor=request.user)
        return Response(BeneficiarySerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="transfer-shop")
    def transfer_shop(self, request, pk=None):
        beneficiary = self.get_object()
        shop_id = request.data.get("shop_id")
        shop = FairPriceShop.objects.filter(id=shop_id).first()
        if not shop:
            return Response(
                {"detail": "Target Fair Price Shop not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        updated = transfer_beneficiary_shop(
            beneficiary, new_shop=shop, actor=request.user
        )
        return Response(BeneficiarySerializer(updated).data)
