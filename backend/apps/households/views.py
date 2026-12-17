from rest_framework import viewsets

from apps.authorization.permissions import HasRoleOrPermission
from apps.authorization.services import scope_queryset_for_user

from .models import FamilyMember, Household
from .serializers import FamilyMemberSerializer, HouseholdSerializer


class HouseholdViewSet(viewsets.ModelViewSet):
    queryset = Household.objects.select_related(
        "state", "district", "mandal", "village"
    ).prefetch_related("members")
    serializer_class = HouseholdSerializer
    filterset_fields = ["state", "district", "mandal", "village", "is_active"]
    search_fields = ["household_code", "head_name", "address_line"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user)

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [
                HasRoleOrPermission(
                    "SUPER_ADMIN",
                    "STATE_ADMIN",
                    "DISTRICT_OFFICER",
                    "MANDAL_OFFICER",
                    "SHOP_DEALER",
                    "PDS_INSPECTOR",
                    perm_code="beneficiaries.view",
                )
            ]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "DISTRICT_OFFICER",
                "MANDAL_OFFICER",
                perm_code="beneficiaries.create",
            )
        ]


class FamilyMemberViewSet(viewsets.ModelViewSet):
    queryset = FamilyMember.objects.select_related("household").all()
    serializer_class = FamilyMemberSerializer
    filterset_fields = ["household", "relationship", "is_verified", "is_active"]
    search_fields = ["full_name", "aadhaar_masked"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [
                HasRoleOrPermission(
                    "SUPER_ADMIN",
                    "STATE_ADMIN",
                    "DISTRICT_OFFICER",
                    "MANDAL_OFFICER",
                    "SHOP_DEALER",
                    perm_code="beneficiaries.view",
                )
            ]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN",
                "DISTRICT_OFFICER",
                "MANDAL_OFFICER",
                perm_code="beneficiaries.create",
            )
        ]
