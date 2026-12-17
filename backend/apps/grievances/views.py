from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import record_audit_log
from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import scope_queryset_for_user
from apps.beneficiaries.models import Beneficiary
from apps.notifications.services import create_notification

from .models import Grievance, GrievanceComment
from .serializers import GrievanceSerializer


class GrievanceViewSet(viewsets.ModelViewSet):
    queryset = (
        Grievance.objects.select_related("beneficiary", "shop", "assigned_to")
        .prefetch_related("comments", "comments__author")
        .all()
    )
    serializer_class = GrievanceSerializer
    filterset_fields = [
        "status",
        "category",
        "priority",
        "escalated",
        "shop",
        "beneficiary",
    ]
    search_fields = [
        "reference_number",
        "subject",
        "description",
        "beneficiary__beneficiary_code",
    ]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role_code == "BENEFICIARY":
            return qs.filter(beneficiary__user=user)
        if user.role_code == "SHOP_DEALER":
            return qs.filter(shop__dealer=user)
        return scope_queryset_for_user(
            qs,
            user,
            state_field="beneficiary__state",
            district_field="beneficiary__district",
            mandal_field="beneficiary__mandal",
        )

    def get_permissions(self):
        if self.action in ("list", "retrieve", "create", "reopen", "add_comment"):
            return [permissions.IsAuthenticated()]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "STATE_ADMIN",
                "DISTRICT_OFFICER",
                "MANDAL_OFFICER",
                "SHOP_DEALER",
                "PDS_INSPECTOR",
                perm_code="grievances.resolve",
            )
        ]

    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        if request.user.role_code == "BENEFICIARY":
            ben = Beneficiary.objects.filter(user=request.user).first()
            if not ben:
                return Response(
                    {"detail": "No beneficiary profile linked to your account."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            data["beneficiary"] = ben.id
            if not data.get("shop") and ben.assigned_shop_id:
                data["shop"] = ben.assigned_shop_id

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        grievance = serializer.save()
        GrievanceComment.objects.create(
            grievance=grievance,
            author=request.user,
            comment="Grievance submitted.",
            status_snapshot="SUBMITTED",
        )
        record_audit_log(
            actor=request.user,
            action="GRIEVANCE_SUBMITTED",
            target_model="Grievance",
            target_id=str(grievance.id),
            reference_id=grievance.reference_number,
        )
        return Response(
            GrievanceSerializer(grievance).data, status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=["post"], url_path="update-status")
    def update_status(self, request, pk=None):
        grievance = self.get_object()
        new_status = request.data.get("status", "UNDER_REVIEW")
        notes = request.data.get("notes", "")
        prev = grievance.status
        grievance.status = new_status
        if new_status == "RESOLVED" and notes:
            grievance.resolution_notes = notes
        grievance.save(update_fields=["status", "resolution_notes", "updated_at"])

        GrievanceComment.objects.create(
            grievance=grievance,
            author=request.user,
            comment=notes or f"Status updated from {prev} to {new_status}.",
            status_snapshot=new_status,
        )
        record_audit_log(
            actor=request.user,
            action="GRIEVANCE_STATUS_UPDATED",
            target_model="Grievance",
            target_id=str(grievance.id),
            previous_values={"status": prev},
            new_values={"status": new_status},
            reference_id=grievance.reference_number,
        )
        if grievance.beneficiary.user_id:
            create_notification(
                recipient=grievance.beneficiary.user,
                title=f"Grievance {grievance.reference_number} Updated",
                message=f"Status changed to {new_status}. {notes}",
                category="GRIEVANCE",
                reference_id=grievance.reference_number,
            )
        return Response(GrievanceSerializer(grievance).data)

    @action(detail=True, methods=["post"])
    def escalate(self, request, pk=None):
        grievance = self.get_object()
        grievance.escalated = True
        grievance.priority = "CRITICAL"
        grievance.save(update_fields=["escalated", "priority", "updated_at"])
        GrievanceComment.objects.create(
            grievance=grievance,
            author=request.user,
            comment=request.data.get(
                "notes", "Grievance escalated to higher authority."
            ),
            status_snapshot=grievance.status,
        )
        return Response(GrievanceSerializer(grievance).data)

    @action(detail=True, methods=["post"])
    def reopen(self, request, pk=None):
        grievance = self.get_object()
        grievance.status = "REOPENED"
        grievance.save(update_fields=["status", "updated_at"])
        GrievanceComment.objects.create(
            grievance=grievance,
            author=request.user,
            comment=request.data.get("notes", "Grievance reopened by beneficiary."),
            status_snapshot="REOPENED",
        )
        return Response(GrievanceSerializer(grievance).data)

    @action(detail=True, methods=["post"], url_path="add-comment")
    def add_comment(self, request, pk=None):
        grievance = self.get_object()
        text = request.data.get("comment", "").strip()
        if not text:
            return Response(
                {"detail": "Comment cannot be empty."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        GrievanceComment.objects.create(
            grievance=grievance,
            author=request.user,
            comment=text,
            status_snapshot=grievance.status,
        )
        return Response(GrievanceSerializer(grievance).data)
