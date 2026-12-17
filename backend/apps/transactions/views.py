from django.db.models import Q
from rest_framework import permissions, viewsets

from .models import Transaction
from .serializers import TransactionSerializer


class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Transaction.objects.select_related(
        "actor", "warehouse", "shop", "beneficiary", "commodity"
    ).all()
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = [
        "transaction_type",
        "status",
        "warehouse",
        "shop",
        "beneficiary",
        "commodity",
        "shop__district",
        "shop__mandal",
    ]
    search_fields = [
        "reference_number",
        "notes",
        "beneficiary__beneficiary_code",
        "shop__shop_code",
    ]
    ordering_fields = ["created_at", "quantity", "transaction_type"]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.is_super_admin:
            return qs
        if user.role_code == "BENEFICIARY":
            return qs.filter(beneficiary__user=user)
        if user.role_code == "SHOP_DEALER":
            return qs.filter(shop__dealer=user)
        if user.role_code == "WAREHOUSE_MANAGER":
            return qs.filter(warehouse__manager=user)
        if user.role_code == "STATE_ADMIN" and user.state_id:
            return qs.filter(
                Q(shop__state_id=user.state_id) | Q(warehouse__state_id=user.state_id)
            )
        if user.role_code in ("DISTRICT_OFFICER", "PDS_INSPECTOR") and user.district_id:
            return qs.filter(
                Q(shop__district_id=user.district_id)
                | Q(warehouse__district_id=user.district_id)
            )
        if user.role_code == "MANDAL_OFFICER" and user.mandal_id:
            return qs.filter(shop__mandal_id=user.mandal_id)
        return qs
