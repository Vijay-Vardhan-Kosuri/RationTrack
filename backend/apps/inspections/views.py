from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import record_audit_log
from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import scope_queryset_for_user
from apps.notifications.services import create_notification

from .models import Inspection, InspectionChecklist
from .serializers import InspectionSerializer


class InspectionViewSet(viewsets.ModelViewSet):
    queryset = (
        Inspection.objects.select_related("shop", "inspector")
        .prefetch_related("checklist_items")
        .all()
    )
    serializer_class = InspectionSerializer
    filterset_fields = ["status", "compliance_status", "shop", "inspector"]
    search_fields = [
        "inspection_number",
        "shop__shop_code",
        "shop__name",
        "irregularities_found",
    ]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role_code == "PDS_INSPECTOR":
            return qs.filter(inspector=user)
        if user.role_code == "SHOP_DEALER":
            return qs.filter(shop__dealer=user)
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
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "STATE_ADMIN",
                "DISTRICT_OFFICER",
                "MANDAL_OFFICER",
                "PDS_INSPECTOR",
                perm_code="inspections.conduct",
            )
        ]

    def perform_create(self, serializer):
        insp = serializer.save()
        create_notification(
            recipient=insp.inspector,
            title=f"Inspection Assigned: {insp.inspection_number}",
            message=f"You are scheduled to inspect {insp.shop.name} ({insp.shop.shop_code}) on {insp.scheduled_date}.",
            category="INSPECTION",
            reference_id=insp.inspection_number,
        )
        record_audit_log(
            actor=self.request.user,
            action="INSPECTION_SCHEDULED",
            target_model="Inspection",
            target_id=str(insp.id),
            reference_id=insp.inspection_number,
        )

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        insp = self.get_object()
        insp.status = request.data.get("status", "COMPLETED")
        insp.compliance_status = request.data.get("compliance_status", "COMPLIANT")
        insp.stock_verified = bool(request.data.get("stock_verified", True))
        insp.records_verified = bool(request.data.get("records_verified", True))
        insp.irregularities_found = request.data.get("irregularities_found", "")
        insp.remarks = request.data.get("remarks", "")
        insp.completed_date = timezone.now().date()
        insp.save()

        checklist = request.data.get("checklist_items", [])
        if isinstance(checklist, list) and checklist:
            insp.checklist_items.all().delete()
            for item in checklist:
                InspectionChecklist.objects.create(
                    inspection=insp,
                    criterion=item.get("criterion", "Standard Check"),
                    passed=bool(item.get("passed", True)),
                    notes=item.get("notes", ""),
                )

        record_audit_log(
            actor=request.user,
            action="INSPECTION_SUBMITTED",
            target_model="Inspection",
            target_id=str(insp.id),
            new_values={
                "compliance_status": insp.compliance_status,
                "status": insp.status,
            },
            reference_id=insp.inspection_number,
        )
        return Response(InspectionSerializer(insp).data, status=status.HTTP_200_OK)
