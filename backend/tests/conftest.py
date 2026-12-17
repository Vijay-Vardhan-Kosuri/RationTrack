from datetime import date, timedelta
from decimal import Decimal
import pytest
from rest_framework.test import APIClient
from apps.accounts.models import User
from apps.authorization.services import assign_role_to_user, ensure_default_rbac
from apps.beneficiaries.models import Beneficiary
from apps.commodities.models import Commodity, CommodityBatch, CommodityPricing
from apps.common.models import District, Mandal, State, Village
from apps.common.utils import hash_aadhaar_token, mask_aadhaar
from apps.entitlements.models import EntitlementRule, EntitlementScheme
from apps.households.models import FamilyMember, Household
from apps.inventory.services import record_warehouse_incoming
from apps.ration_cards.models import RationCard, RationCardCategory
from apps.ration_shops.models import FairPriceShop
from apps.warehouses.models import Warehouse


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def rbac_setup(db):
    ensure_default_rbac()
    return True


@pytest.fixture
def geo_hierarchy(db):
    state = State.objects.create(code="TS", name="Telangana")
    district1 = District.objects.create(state=state, code="TS-HYD", name="Hyderabad")
    district2 = District.objects.create(state=state, code="TS-RR", name="Rangareddy")
    mandal1 = Mandal.objects.create(district=district1, code="HYD-AMB", name="Amberpet")
    mandal2 = Mandal.objects.create(district=district2, code="RR-RJN", name="Rajendranagar")
    village1 = Village.objects.create(mandal=mandal1, code="AMB-GOL", name="Golnaka", pincode="500013")
    village2 = Village.objects.create(mandal=mandal2, code="RJN-ATT", name="Attapur", pincode="500048")
    return {
        "state": state,
        "district1": district1,
        "district2": district2,
        "mandal1": mandal1,
        "mandal2": mandal2,
        "village1": village1,
        "village2": village2,
    }


@pytest.fixture
def role_users(db, rbac_setup, geo_hierarchy):
    specs = [
        ("superadmin@test.gov", "su", "Super Admin", "SUPER_ADMIN", geo_hierarchy["state"], None, None, True),
        ("state@test.gov", "sa", "State Admin", "STATE_ADMIN", geo_hierarchy["state"], None, None, False),
        ("dso1@test.gov", "dso1", "DSO 1", "DISTRICT_OFFICER", geo_hierarchy["state"], geo_hierarchy["district1"], None, False),
        ("dso2@test.gov", "dso2", "DSO 2", "DISTRICT_OFFICER", geo_hierarchy["state"], geo_hierarchy["district2"], None, False),
        ("mso1@test.gov", "mso1", "MSO 1", "MANDAL_OFFICER", geo_hierarchy["state"], geo_hierarchy["district1"], geo_hierarchy["mandal1"], False),
        ("wh1@test.gov", "wh1", "WH Mgr 1", "WAREHOUSE_MANAGER", geo_hierarchy["state"], geo_hierarchy["district1"], None, False),
        ("dealer1@test.gov", "dealer1", "Dealer 1", "SHOP_DEALER", geo_hierarchy["state"], geo_hierarchy["district1"], geo_hierarchy["mandal1"], False),
        ("dealer2@test.gov", "dealer2", "Dealer 2", "SHOP_DEALER", geo_hierarchy["state"], geo_hierarchy["district2"], geo_hierarchy["mandal2"], False),
        ("insp1@test.gov", "insp1", "Inspector 1", "PDS_INSPECTOR", geo_hierarchy["state"], geo_hierarchy["district1"], geo_hierarchy["mandal1"], False),
        ("ben1@test.gov", "ben1", "Beneficiary 1", "BENEFICIARY", geo_hierarchy["state"], geo_hierarchy["district1"], geo_hierarchy["mandal1"], False),
        ("ben2@test.gov", "ben2", "Beneficiary 2", "BENEFICIARY", geo_hierarchy["state"], geo_hierarchy["district2"], geo_hierarchy["mandal2"], False),
    ]
    out = {}
    for email, uname, fname, rcode, st, dist, mnd, is_su in specs:
        u = User.objects.create_user(
            email=email,
            username=uname,
            full_name=fname,
            password="TestPass@123",
            role_code=rcode,
            state=st,
            district=dist,
            mandal=mnd,
            is_staff=is_su,
            is_superuser=is_su,
        )
        assign_role_to_user(u, rcode)
        out[uname] = u
    return out


@pytest.fixture
def core_pds_data(db, geo_hierarchy, role_users):
    cat_phh = RationCardCategory.objects.create(code="PHH", name="Priority Household", state=geo_hierarchy["state"])
    cat_aay = RationCardCategory.objects.create(code="AAY", name="Antyodaya Anna Yojana", state=geo_hierarchy["state"])

    rice = Commodity.objects.create(code="RICE", name="Fortified Rice", unit="KG", base_price_per_unit=Decimal("1.00"))
    wheat = Commodity.objects.create(code="WHEAT", name="Whole Wheat", unit="KG", base_price_per_unit=Decimal("2.00"))
    sugar = Commodity.objects.create(code="SUGAR", name="PDS Sugar", unit="KG", base_price_per_unit=Decimal("13.50"))

    CommodityPricing.objects.create(
        commodity=rice, state=geo_hierarchy["state"], card_category_code="PHH",
        subsidized_price=Decimal("1.00"), effective_from=date(2026, 1, 1),
    )
    batch = CommodityBatch.objects.create(
        commodity=rice, batch_number="BATCH-TEST-01",
        procurement_date=date(2026, 11, 1), expiry_date=date(2027, 11, 1),
    )

    wh1 = Warehouse.objects.create(
        code="WH-01", name="Hyderabad Godown", state=geo_hierarchy["state"],
        district=geo_hierarchy["district1"], address="Sanathnagar", manager=role_users["wh1"],
    )
    record_warehouse_incoming(warehouse=wh1, commodity=rice, quantity=Decimal("5000.000"), batch=batch, actor=role_users["wh1"])
    record_warehouse_incoming(warehouse=wh1, commodity=wheat, quantity=Decimal("3000.000"), actor=role_users["wh1"])

    shop1 = FairPriceShop.objects.create(
        shop_code="FPS-01", name="Golnaka FPS 01",
        state=geo_hierarchy["state"], district=geo_hierarchy["district1"],
        mandal=geo_hierarchy["mandal1"], village=geo_hierarchy["village1"],
        address="Golnaka", dealer=role_users["dealer1"], inspector=role_users["insp1"],
    )
    shop2 = FairPriceShop.objects.create(
        shop_code="FPS-02", name="Attapur FPS 02",
        state=geo_hierarchy["state"], district=geo_hierarchy["district2"],
        mandal=geo_hierarchy["mandal2"], village=geo_hierarchy["village2"],
        address="Attapur", dealer=role_users["dealer2"],
    )

    hh1 = Household.objects.create(
        household_code="HH-001", head_name="Beneficiary One", address_line="H.No 1-1",
        state=geo_hierarchy["state"], district=geo_hierarchy["district1"],
        mandal=geo_hierarchy["mandal1"], village=geo_hierarchy["village1"],
    )
    FamilyMember.objects.create(household=hh1, full_name="Beneficiary One", relationship="HEAD", gender="M", age=40, aadhaar_masked=mask_aadhaar("111122223333"), aadhaar_digest=hash_aadhaar_token("111122223333"), is_verified=True)
    FamilyMember.objects.create(household=hh1, full_name="Spouse One", relationship="SPOUSE", gender="F", age=36, aadhaar_masked=mask_aadhaar("111122223334"), aadhaar_digest=hash_aadhaar_token("111122223334"), is_verified=True)

    card1 = RationCard.objects.create(
        card_number="RC-001", household=hh1, category=cat_phh, status="ACTIVE",
        issued_date=date(2026, 1, 1), expiry_date=date(2030, 1, 1),
    )
    ben1 = Beneficiary.objects.create(
        beneficiary_code="BEN-001", user=role_users["ben1"], household=hh1, assigned_shop=shop1,
        full_name="Beneficiary One", phone="9000000001", aadhaar_masked="XXXX-XXXX-3333",
        aadhaar_digest=hash_aadhaar_token("111122223333"), aadhaar_verified=True,
        is_eligible=True, approval_status="APPROVED",
        state=geo_hierarchy["state"], district=geo_hierarchy["district1"],
        mandal=geo_hierarchy["mandal1"], village=geo_hierarchy["village1"],
    )

    hh2 = Household.objects.create(
        household_code="HH-002", head_name="Beneficiary Two", address_line="H.No 2-2",
        state=geo_hierarchy["state"], district=geo_hierarchy["district2"],
        mandal=geo_hierarchy["mandal2"], village=geo_hierarchy["village2"],
    )
    FamilyMember.objects.create(household=hh2, full_name="Beneficiary Two", relationship="HEAD", gender="F", age=50, is_verified=True)
    card2 = RationCard.objects.create(card_number="RC-002", household=hh2, category=cat_aay, status="PENDING")
    ben2 = Beneficiary.objects.create(
        beneficiary_code="BEN-002", user=role_users["ben2"], household=hh2, assigned_shop=shop2,
        full_name="Beneficiary Two", phone="9000000002", aadhaar_masked="XXXX-XXXX-4444",
        aadhaar_digest=hash_aadhaar_token("111122224444"), aadhaar_verified=True,
        is_eligible=True, approval_status="PENDING",
        state=geo_hierarchy["state"], district=geo_hierarchy["district2"],
        mandal=geo_hierarchy["mandal2"], village=geo_hierarchy["village2"],
    )

    scheme = EntitlementScheme.objects.create(
        code="PHH-2026", name="PHH Monthly Scheme", state=geo_hierarchy["state"],
        card_category=cat_phh, effective_from=date(2026, 1, 1),
    )
    EntitlementRule.objects.create(scheme=scheme, commodity=rice, calculation_mode="PER_MEMBER", quantity=Decimal("5.000"))
    EntitlementRule.objects.create(scheme=scheme, commodity=wheat, calculation_mode="PER_MEMBER", quantity=Decimal("2.000"))

    return {
        "cat_phh": cat_phh,
        "cat_aay": cat_aay,
        "rice": rice,
        "wheat": wheat,
        "sugar": sugar,
        "batch": batch,
        "wh1": wh1,
        "shop1": shop1,
        "shop2": shop2,
        "hh1": hh1,
        "hh2": hh2,
        "card1": card1,
        "card2": card2,
        "ben1": ben1,
        "ben2": ben2,
        "scheme": scheme,
    }
