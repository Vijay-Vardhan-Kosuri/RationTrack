from decimal import Decimal
import pytest
from rest_framework import status
from apps.entitlements.models import MonthlyEntitlement
from apps.entitlements.services import generate_monthly_entitlements
from apps.inventory.services import add_shop_stock

@pytest.mark.django_db
def test_create_distribution_and_receipt_api(api_client, role_users, core_pds_data):
    add_shop_stock(shop=core_pds_data["shop1"], commodity=core_pds_data["rice"], quantity=Decimal("100.000"), actor=role_users["dealer1"])
    generate_monthly_entitlements(period_month="2026-12", actor=role_users["dso1"])
    ent = MonthlyEntitlement.objects.get(beneficiary=core_pds_data["ben1"], period_month="2026-12")

    api_client.force_authenticate(user=role_users["dealer1"])
    res = api_client.post("/api/v1/distributions/records/", {
        "beneficiary": core_pds_data["ben1"].id,
        "entitlement": ent.id,
        "idempotency_key": "api-dist-1",
        "items": [{"commodity": core_pds_data["rice"].id, "quantity": "4.000"}],
    }, format="json")
    assert res.status_code == status.HTTP_201_CREATED
    receipt = api_client.get(f"/api/v1/distributions/records/{res.data['id']}/receipt/")
    assert receipt.status_code == status.HTTP_200_OK
