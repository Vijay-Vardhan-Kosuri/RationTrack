from decimal import Decimal
import pytest
from rest_framework import status
from apps.entitlements.models import MonthlyEntitlement
from apps.entitlements.services import generate_monthly_entitlements
from apps.inventory.services import add_shop_stock

@pytest.mark.django_db
def test_scenario_4_partial_distribution_updates_remaining_balance(api_client, role_users, core_pds_data):
    add_shop_stock(shop=core_pds_data["shop1"], commodity=core_pds_data["rice"], quantity=Decimal("100.000"), actor=role_users["dealer1"])
    generate_monthly_entitlements(period_month="2026-12", actor=role_users["dso1"])
    ent = MonthlyEntitlement.objects.get(beneficiary=core_pds_data["ben1"], period_month="2026-12")

    api_client.force_authenticate(user=role_users["dealer1"])
    d1 = api_client.post("/api/v1/distributions/records/", {
        "beneficiary": core_pds_data["ben1"].id, "entitlement": ent.id, "idempotency_key": "part-1",
        "items": [{"commodity": core_pds_data["rice"].id, "quantity": "3.000"}],
    }, format="json")
    assert d1.status_code == status.HTTP_201_CREATED
    ent.refresh_from_db()
    assert ent.status == "PARTIALLY_CLAIMED"
    assert ent.items.get(commodity=core_pds_data["rice"]).remaining_quantity == Decimal("7.000")
