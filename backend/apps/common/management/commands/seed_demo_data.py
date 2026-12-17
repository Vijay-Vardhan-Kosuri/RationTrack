from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.allocations.models import StockRequest
from apps.allocations.services import (
    approve_stock_request,
    confirm_receipt,
    dispatch_stock_request,
)
from apps.authorization.services import assign_role_to_user, ensure_default_rbac
from apps.beneficiaries.models import Beneficiary
from apps.commodities.models import Commodity, CommodityBatch, CommodityPricing
from apps.common.models import District, Mandal, State, SystemConfiguration, Village
from apps.common.utils import hash_aadhaar_token, mask_aadhaar
from apps.entitlements.models import EntitlementRule, EntitlementScheme
from apps.entitlements.services import generate_monthly_entitlements
from apps.grievances.models import Grievance, GrievanceComment
from apps.households.models import FamilyMember, Household
from apps.inspections.models import Inspection, InspectionChecklist
from apps.inventory.services import record_warehouse_incoming
from apps.ration_cards.models import RationCard, RationCardCategory
from apps.ration_shops.models import FairPriceShop
from apps.warehouses.models import Warehouse


class Command(BaseCommand):
    help = "Seed realistic synthetic demo data for RationTrack PDS (development/demo only)."

    def handle(self, *args, **options):
        self.stdout.write("Seeding RBAC roles and permissions...")
        ensure_default_rbac()

        # 1. Administrative hierarchy
        ts, _ = State.objects.get_or_create(code="TS", defaults={"name": "Telangana"})
        ap, _ = State.objects.get_or_create(
            code="AP", defaults={"name": "Andhra Pradesh"}
        )

        hyd, _ = District.objects.get_or_create(
            state=ts, code="TS-HYD", defaults={"name": "Hyderabad"}
        )
        rr, _ = District.objects.get_or_create(
            state=ts, code="TS-RR", defaults={"name": "Rangareddy"}
        )
        vja, _ = District.objects.get_or_create(
            state=ap, code="AP-NTR", defaults={"name": "NTR Vijayawada"}
        )

        m_amberpet, _ = Mandal.objects.get_or_create(
            district=hyd, code="HYD-AMB", defaults={"name": "Amberpet"}
        )
        m_khairatabad, _ = Mandal.objects.get_or_create(
            district=hyd, code="HYD-KHR", defaults={"name": "Khairatabad"}
        )
        m_rajendra, _ = Mandal.objects.get_or_create(
            district=rr, code="RR-RJN", defaults={"name": "Rajendranagar"}
        )
        m_vja_central, _ = Mandal.objects.get_or_create(
            district=vja, code="NTR-CEN", defaults={"name": "Vijayawada Central"}
        )

        v_golnaka, _ = Village.objects.get_or_create(
            mandal=m_amberpet,
            code="AMB-GOL",
            defaults={"name": "Golnaka", "pincode": "500013"},
        )
        v_somajiguda, _ = Village.objects.get_or_create(
            mandal=m_khairatabad,
            code="KHR-SOM",
            defaults={"name": "Somajiguda", "pincode": "500082"},
        )
        v_attapur, _ = Village.objects.get_or_create(
            mandal=m_rajendra,
            code="RJN-ATT",
            defaults={"name": "Attapur", "pincode": "500048"},
        )
        v_patamata, _ = Village.objects.get_or_create(
            mandal=m_vja_central,
            code="NTR-PAT",
            defaults={"name": "Patamata", "pincode": "520010"},
        )

        # 2. Demo Users (8 Roles)
        demo_users_spec = [
            (
                "superadmin@rationtrack.gov.in",
                "superadmin",
                "Arvind Rao (Super Admin)",
                "SUPER_ADMIN",
                ts,
                None,
                None,
                True,
            ),
            (
                "stateadmin@rationtrack.gov.in",
                "stateadmin",
                "Lakshmi Narayana (State Admin)",
                "STATE_ADMIN",
                ts,
                None,
                None,
                False,
            ),
            (
                "dso.hyd@rationtrack.gov.in",
                "dso_hyd",
                "Rajeshwari Devi (DSO Hyderabad)",
                "DISTRICT_OFFICER",
                ts,
                hyd,
                None,
                False,
            ),
            (
                "mso.amberpet@rationtrack.gov.in",
                "mso_amb",
                "Srinivasulu K (MSO Amberpet)",
                "MANDAL_OFFICER",
                ts,
                hyd,
                m_amberpet,
                False,
            ),
            (
                "warehouse.hyd@rationtrack.gov.in",
                "wh_hyd",
                "Prakash Reddy (Warehouse Mgr)",
                "WAREHOUSE_MANAGER",
                ts,
                hyd,
                None,
                False,
            ),
            (
                "dealer.fps101@rationtrack.gov.in",
                "dealer_101",
                "Mahesh Babu (FPS-101 Dealer)",
                "SHOP_DEALER",
                ts,
                hyd,
                m_amberpet,
                False,
            ),
            (
                "inspector.hyd@rationtrack.gov.in",
                "insp_hyd",
                "Anitha Kumari (PDS Inspector)",
                "PDS_INSPECTOR",
                ts,
                hyd,
                m_amberpet,
                False,
            ),
            (
                "beneficiary1@rationtrack.gov.in",
                "ben_ramesh",
                "Ramesh Kumar (Beneficiary)",
                "BENEFICIARY",
                ts,
                hyd,
                m_amberpet,
                False,
            ),
        ]
        users = {}
        for (
            email,
            username,
            full_name,
            role_code,
            st,
            dist,
            mnd,
            is_su,
        ) in demo_users_spec:
            u, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": username,
                    "full_name": full_name,
                    "role_code": role_code,
                    "state": st,
                    "district": dist,
                    "mandal": mnd,
                    "is_staff": is_su,
                    "is_superuser": is_su,
                    "phone": "9000011122",
                },
            )
            if created:
                u.set_password("Demo@12345")
                u.save()
            assign_role_to_user(u, role_code)
            users[role_code] = u

        # 3. Ration Card Categories & Commodities
        cat_phh, _ = RationCardCategory.objects.get_or_create(
            code="PHH", defaults={"name": "Priority Household (PHH)", "state": ts}
        )
        cat_aay, _ = RationCardCategory.objects.get_or_create(
            code="AAY", defaults={"name": "Antyodaya Anna Yojana (AAY)", "state": ts}
        )

        rice, _ = Commodity.objects.get_or_create(
            code="RICE",
            defaults={
                "name": "Fortified Rice",
                "category": "FOOD_GRAIN",
                "unit": "KG",
                "base_price_per_unit": Decimal("1.00"),
            },
        )
        wheat, _ = Commodity.objects.get_or_create(
            code="WHEAT",
            defaults={
                "name": "Whole Wheat",
                "category": "FOOD_GRAIN",
                "unit": "KG",
                "base_price_per_unit": Decimal("2.00"),
            },
        )
        sugar, _ = Commodity.objects.get_or_create(
            code="SUGAR",
            defaults={
                "name": "PDS Sugar",
                "category": "ESSENTIAL",
                "unit": "KG",
                "base_price_per_unit": Decimal("13.50"),
            },
        )
        dal, _ = Commodity.objects.get_or_create(
            code="TOOR_DAL",
            defaults={
                "name": "Toor Dal",
                "category": "PULSES",
                "unit": "KG",
                "base_price_per_unit": Decimal("25.00"),
            },
        )

        for comm, price in [
            (rice, "1.00"),
            (wheat, "2.00"),
            (sugar, "13.50"),
            (dal, "25.00"),
        ]:
            CommodityPricing.objects.get_or_create(
                commodity=comm,
                state=ts,
                card_category_code="PHH",
                effective_from=date(2026, 1, 1),
                defaults={"subsidized_price": Decimal(price)},
            )
            CommodityPricing.objects.get_or_create(
                commodity=comm,
                state=ts,
                card_category_code="AAY",
                effective_from=date(2026, 1, 1),
                defaults={
                    "subsidized_price": (
                        Decimal("0.00") if comm == rice else Decimal(price)
                    )
                },
            )

        b_rice, _ = CommodityBatch.objects.get_or_create(
            batch_number="BATCH-RICE-2026-01",
            defaults={
                "commodity": rice,
                "procurement_date": date(2026, 11, 15),
                "expiry_date": date(2027, 11, 15),
                "supplier_name": "FCI Telangana",
            },
        )

        # 4. Warehouses & Fair Price Shops
        wh_hyd, _ = Warehouse.objects.get_or_create(
            code="WH-HYD-01",
            defaults={
                "name": "Hyderabad Central MLS Godown",
                "state": ts,
                "district": hyd,
                "address": "Sanathnagar Industrial Estate",
                "capacity_mt": Decimal("2500.000"),
                "manager": users["WAREHOUSE_MANAGER"],
            },
        )
        wh_rr, _ = Warehouse.objects.get_or_create(
            code="WH-RR-01",
            defaults={
                "name": "Rangareddy District Depot",
                "state": ts,
                "district": rr,
                "address": "Shamshabad Road",
                "capacity_mt": Decimal("1800.000"),
            },
        )

        fps_101, _ = FairPriceShop.objects.get_or_create(
            shop_code="FPS-HYD-101",
            defaults={
                "name": "Golnaka Fair Price Shop 101",
                "state": ts,
                "district": hyd,
                "mandal": m_amberpet,
                "village": v_golnaka,
                "address": "Plot 12, Golnaka Main Rd",
                "dealer": users["SHOP_DEALER"],
                "inspector": users["PDS_INSPECTOR"],
                "capacity_mt": Decimal("45.000"),
            },
        )
        fps_102, _ = FairPriceShop.objects.get_or_create(
            shop_code="FPS-HYD-102",
            defaults={
                "name": "Somajiguda Fair Price Shop 102",
                "state": ts,
                "district": hyd,
                "mandal": m_khairatabad,
                "village": v_somajiguda,
                "address": "Lane 4, Somajiguda",
                "inspector": users["PDS_INSPECTOR"],
                "capacity_mt": Decimal("40.000"),
            },
        )

        # Seed Warehouse Inventory if empty
        if not wh_hyd.inventories.exists():
            record_warehouse_incoming(
                warehouse=wh_hyd,
                commodity=rice,
                quantity=Decimal("15000.000"),
                batch=b_rice,
                actor=users["WAREHOUSE_MANAGER"],
                notes="Initial Q4 FCI stock",
            )
            record_warehouse_incoming(
                warehouse=wh_hyd,
                commodity=wheat,
                quantity=Decimal("8000.000"),
                actor=users["WAREHOUSE_MANAGER"],
                notes="Initial Q4 wheat stock",
            )
            record_warehouse_incoming(
                warehouse=wh_hyd,
                commodity=sugar,
                quantity=Decimal("2500.000"),
                actor=users["WAREHOUSE_MANAGER"],
                notes="Initial sugar stock",
            )
            record_warehouse_incoming(
                warehouse=wh_hyd,
                commodity=dal,
                quantity=Decimal("3000.000"),
                actor=users["WAREHOUSE_MANAGER"],
                notes="Initial toor dal stock",
            )

        # 5. Households, Ration Cards & Beneficiaries
        hh1, _ = Household.objects.get_or_create(
            household_code="HH-HYD-0001",
            defaults={
                "head_name": "Ramesh Kumar",
                "address_line": "H.No 4-2-18, Golnaka",
                "pincode": "500013",
                "state": ts,
                "district": hyd,
                "mandal": m_amberpet,
                "village": v_golnaka,
                "annual_income": Decimal("96000.00"),
            },
        )
        if not hh1.members.exists():
            FamilyMember.objects.create(
                household=hh1,
                full_name="Ramesh Kumar",
                relationship="HEAD",
                gender="M",
                age=42,
                aadhaar_masked=mask_aadhaar("999900001001"),
                aadhaar_digest=hash_aadhaar_token("999900001001"),
                is_verified=True,
            )
            FamilyMember.objects.create(
                household=hh1,
                full_name="Padma Devi",
                relationship="SPOUSE",
                gender="F",
                age=38,
                aadhaar_masked=mask_aadhaar("999900001002"),
                aadhaar_digest=hash_aadhaar_token("999900001002"),
                is_verified=True,
            )
            FamilyMember.objects.create(
                household=hh1,
                full_name="Karthik Kumar",
                relationship="CHILD",
                gender="M",
                age=14,
                aadhaar_masked=mask_aadhaar("999900001003"),
                aadhaar_digest=hash_aadhaar_token("999900001003"),
                is_verified=True,
            )
            FamilyMember.objects.create(
                household=hh1,
                full_name="Divya Kumari",
                relationship="CHILD",
                gender="F",
                age=10,
                aadhaar_masked=mask_aadhaar("999900001004"),
                aadhaar_digest=hash_aadhaar_token("999900001004"),
                is_verified=True,
            )

        card1, _ = RationCard.objects.get_or_create(
            card_number="TS-HYD-2026-000101",
            defaults={
                "household": hh1,
                "category": cat_phh,
                "status": "ACTIVE",
                "issued_date": date(2025, 1, 15),
                "expiry_date": date(2030, 1, 15),
                "approved_by": users["DISTRICT_OFFICER"],
            },
        )
        ben1, _ = Beneficiary.objects.get_or_create(
            beneficiary_code="BEN-HYD-0001",
            defaults={
                "user": users["BENEFICIARY"],
                "household": hh1,
                "assigned_shop": fps_101,
                "full_name": "Ramesh Kumar",
                "phone": "9876543210",
                "aadhaar_masked": "XXXX-XXXX-1001",
                "aadhaar_digest": hash_aadhaar_token("999900001001"),
                "aadhaar_verified": True,
                "is_eligible": True,
                "approval_status": "APPROVED",
                "state": ts,
                "district": hyd,
                "mandal": m_amberpet,
                "village": v_golnaka,
                "approved_by": users["MANDAL_OFFICER"],
            },
        )

        hh2, _ = Household.objects.get_or_create(
            household_code="HH-HYD-0002",
            defaults={
                "head_name": "Sujatha Bai",
                "address_line": "H.No 8-1-44, Golnaka",
                "pincode": "500013",
                "state": ts,
                "district": hyd,
                "mandal": m_amberpet,
                "village": v_golnaka,
                "annual_income": Decimal("48000.00"),
            },
        )
        if not hh2.members.exists():
            FamilyMember.objects.create(
                household=hh2,
                full_name="Sujatha Bai",
                relationship="HEAD",
                gender="F",
                age=54,
                aadhaar_masked=mask_aadhaar("999900002001"),
                aadhaar_digest=hash_aadhaar_token("999900002001"),
                is_verified=True,
            )
            FamilyMember.objects.create(
                household=hh2,
                full_name="Ravi Teja",
                relationship="CHILD",
                gender="M",
                age=22,
                aadhaar_masked=mask_aadhaar("999900002002"),
                aadhaar_digest=hash_aadhaar_token("999900002002"),
                is_verified=True,
            )

        RationCard.objects.get_or_create(
            card_number="TS-HYD-2026-000102",
            defaults={
                "household": hh2,
                "category": cat_aay,
                "status": "ACTIVE",
                "issued_date": date(2025, 2, 1),
                "expiry_date": date(2030, 2, 1),
                "approved_by": users["DISTRICT_OFFICER"],
            },
        )
        Beneficiary.objects.get_or_create(
            beneficiary_code="BEN-HYD-0002",
            defaults={
                "household": hh2,
                "assigned_shop": fps_101,
                "full_name": "Sujatha Bai",
                "phone": "9876543211",
                "aadhaar_masked": "XXXX-XXXX-2001",
                "aadhaar_digest": hash_aadhaar_token("999900002001"),
                "aadhaar_verified": True,
                "is_eligible": True,
                "approval_status": "APPROVED",
                "state": ts,
                "district": hyd,
                "mandal": m_amberpet,
                "village": v_golnaka,
                "approved_by": users["MANDAL_OFFICER"],
            },
        )

        # 6. Entitlement Schemes & Rules
        sch_phh, _ = EntitlementScheme.objects.get_or_create(
            code="NFSA-PHH-2026",
            defaults={
                "name": "NFSA Priority Household Scheme",
                "state": ts,
                "card_category": cat_phh,
                "effective_from": date(2026, 1, 1),
            },
        )
        EntitlementRule.objects.get_or_create(
            scheme=sch_phh,
            commodity=rice,
            defaults={"calculation_mode": "PER_MEMBER", "quantity": Decimal("5.000")},
        )
        EntitlementRule.objects.get_or_create(
            scheme=sch_phh,
            commodity=wheat,
            defaults={"calculation_mode": "PER_MEMBER", "quantity": Decimal("2.000")},
        )
        EntitlementRule.objects.get_or_create(
            scheme=sch_phh,
            commodity=sugar,
            defaults={
                "calculation_mode": "PER_HOUSEHOLD",
                "quantity": Decimal("1.000"),
            },
        )

        sch_aay, _ = EntitlementScheme.objects.get_or_create(
            code="AAY-ANTYODAYA-2026",
            defaults={
                "name": "Antyodaya Anna Yojana Scheme",
                "state": ts,
                "card_category": cat_aay,
                "effective_from": date(2026, 1, 1),
            },
        )
        EntitlementRule.objects.get_or_create(
            scheme=sch_aay,
            commodity=rice,
            defaults={
                "calculation_mode": "PER_HOUSEHOLD",
                "quantity": Decimal("35.000"),
            },
        )
        EntitlementRule.objects.get_or_create(
            scheme=sch_aay,
            commodity=sugar,
            defaults={
                "calculation_mode": "PER_HOUSEHOLD",
                "quantity": Decimal("1.000"),
            },
        )
        EntitlementRule.objects.get_or_create(
            scheme=sch_aay,
            commodity=dal,
            defaults={
                "calculation_mode": "PER_HOUSEHOLD",
                "quantity": Decimal("2.000"),
            },
        )

        current_month = timezone.now().strftime("%Y-%m")
        generate_monthly_entitlements(
            period_month=current_month, actor=users["DISTRICT_OFFICER"]
        )

        # 7. Stock Allocation -> Dispatch -> Receipt (so FPS-101 has live inventory)
        if not StockRequest.objects.exists():
            req1 = StockRequest.objects.create(
                request_number="REQ-DEMO-1001",
                warehouse=wh_hyd,
                shop=fps_101,
                commodity=rice,
                requested_quantity=Decimal("1000.000"),
                requested_by=users["SHOP_DEALER"],
                remarks="Monthly rice allocation for FPS-101",
            )
            approve_stock_request(
                req1,
                actor=users["DISTRICT_OFFICER"],
                approved_quantity=Decimal("1000.000"),
            )
            dispatch_stock_request(
                req1, actor=users["WAREHOUSE_MANAGER"], vehicle_number="TS-09-UB-4512"
            )
            confirm_receipt(
                req1,
                actor=users["SHOP_DEALER"],
                notes="Received 1000 KG rice in good condition",
            )

            req2 = StockRequest.objects.create(
                request_number="REQ-DEMO-1002",
                warehouse=wh_hyd,
                shop=fps_101,
                commodity=wheat,
                requested_quantity=Decimal("400.000"),
                requested_by=users["SHOP_DEALER"],
                remarks="Monthly wheat allocation",
            )
            approve_stock_request(
                req2,
                actor=users["DISTRICT_OFFICER"],
                approved_quantity=Decimal("400.000"),
            )
            dispatch_stock_request(
                req2, actor=users["WAREHOUSE_MANAGER"], vehicle_number="TS-09-UB-4512"
            )
            confirm_receipt(req2, actor=users["SHOP_DEALER"])

            StockRequest.objects.create(
                request_number="REQ-DEMO-1003",
                warehouse=wh_hyd,
                shop=fps_101,
                commodity=sugar,
                requested_quantity=Decimal("100.000"),
                requested_by=users["SHOP_DEALER"],
                remarks="Pending sugar request for approval",
            )

        # 8. Sample Grievance & Inspection
        if not Grievance.objects.exists():
            grv = Grievance.objects.create(
                reference_number="GRV-DEMO-001",
                beneficiary=ben1,
                shop=fps_101,
                category="STOCK_UNAVAILABLE",
                priority="MEDIUM",
                subject="Toor Dal stock unavailable during morning hours",
                description="Visited FPS-101 at 9:30 AM and Toor Dal stock was awaiting replenishment.",
                status="UNDER_REVIEW",
                assigned_to=users["MANDAL_OFFICER"],
            )
            GrievanceComment.objects.create(
                grievance=grv,
                author=users["BENEFICIARY"],
                comment="Submitted complaint.",
                status_snapshot="SUBMITTED",
            )
            GrievanceComment.objects.create(
                grievance=grv,
                author=users["MANDAL_OFFICER"],
                comment="Checking with warehouse dispatch team.",
                status_snapshot="UNDER_REVIEW",
            )

        if not Inspection.objects.exists():
            insp = Inspection.objects.create(
                inspection_number="INSP-DEMO-001",
                shop=fps_101,
                inspector=users["PDS_INSPECTOR"],
                scheduled_date=timezone.now().date() - timedelta(days=3),
                completed_date=timezone.now().date() - timedelta(days=3),
                status="COMPLETED",
                compliance_status="COMPLIANT",
                stock_verified=True,
                records_verified=True,
                remarks="Electronic weighing scale calibrated and stock register matches physical inventory.",
            )
            InspectionChecklist.objects.create(
                inspection=insp, criterion="Stock Board Displayed", passed=True
            )
            InspectionChecklist.objects.create(
                inspection=insp, criterion="Weighing Scale Calibrated", passed=True
            )

        SystemConfiguration.objects.get_or_create(
            key="DISTRIBUTION_WINDOW_DAYS",
            defaults={
                "value": "1-25",
                "description": "Monthly ration distribution window days",
                "is_public": True,
            },
        )
        self.stdout.write(
            self.style.SUCCESS("RationTrack demo data seeded successfully.")
        )
