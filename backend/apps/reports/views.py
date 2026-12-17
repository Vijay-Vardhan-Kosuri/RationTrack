import csv
import io

from django.db.models import Count, Sum
from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.allocations.models import StockRequest
from apps.beneficiaries.models import Beneficiary
from apps.commodities.models import Commodity
from apps.common.models import District
from apps.distributions.models import Distribution, DistributionItem
from apps.entitlements.models import MonthlyEntitlement
from apps.grievances.models import Grievance
from apps.inspections.models import Inspection
from apps.inventory.models import ShopInventory, WarehouseInventory
from apps.ration_cards.models import RationCard
from apps.ration_shops.models import FairPriceShop
from apps.warehouses.models import Warehouse


class DashboardSummaryView(APIView):
    """Role-scoped live dashboard metrics computed directly from database records."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        role = user.role_code

        ben_qs = Beneficiary.objects.all()
        card_qs = RationCard.objects.all()
        shop_qs = FairPriceShop.objects.all()
        wh_qs = Warehouse.objects.all()
        dist_qs = Distribution.objects.filter(status="COMPLETED")
        grv_qs = Grievance.objects.all()
        req_qs = StockRequest.objects.all()
        wh_inv_qs = WarehouseInventory.objects.all()
        shop_inv_qs = ShopInventory.objects.all()

        if role == "STATE_ADMIN" and user.state_id:
            ben_qs = ben_qs.filter(state_id=user.state_id)
            shop_qs = shop_qs.filter(state_id=user.state_id)
            wh_qs = wh_qs.filter(state_id=user.state_id)
            dist_qs = dist_qs.filter(shop__state_id=user.state_id)
            grv_qs = grv_qs.filter(beneficiary__state_id=user.state_id)
        elif role in ("DISTRICT_OFFICER", "PDS_INSPECTOR") and user.district_id:
            ben_qs = ben_qs.filter(district_id=user.district_id)
            shop_qs = shop_qs.filter(district_id=user.district_id)
            wh_qs = wh_qs.filter(district_id=user.district_id)
            dist_qs = dist_qs.filter(shop__district_id=user.district_id)
            grv_qs = grv_qs.filter(beneficiary__district_id=user.district_id)
            req_qs = req_qs.filter(shop__district_id=user.district_id)
        elif role == "MANDAL_OFFICER" and user.mandal_id:
            ben_qs = ben_qs.filter(mandal_id=user.mandal_id)
            shop_qs = shop_qs.filter(mandal_id=user.mandal_id)
            dist_qs = dist_qs.filter(shop__mandal_id=user.mandal_id)
            grv_qs = grv_qs.filter(beneficiary__mandal_id=user.mandal_id)
        elif role == "WAREHOUSE_MANAGER":
            wh_qs = wh_qs.filter(manager=user)
            wh_inv_qs = wh_inv_qs.filter(warehouse__manager=user)
            req_qs = req_qs.filter(warehouse__manager=user)
        elif role == "SHOP_DEALER":
            shop_qs = shop_qs.filter(dealer=user)
            ben_qs = ben_qs.filter(assigned_shop__dealer=user)
            shop_inv_qs = shop_inv_qs.filter(shop__dealer=user)
            dist_qs = dist_qs.filter(shop__dealer=user)
            grv_qs = grv_qs.filter(shop__dealer=user)
        elif role == "BENEFICIARY":
            ben_qs = ben_qs.filter(user=user)
            dist_qs = dist_qs.filter(beneficiary__user=user)
            grv_qs = grv_qs.filter(beneficiary__user=user)

        today = timezone.now().date()
        current_month = today.strftime("%Y-%m")

        commodity_stock = list(
            wh_inv_qs.values("commodity__name", "commodity__unit")
            .annotate(total_qty=Sum("quantity_available"))
            .order_by("commodity__name")
        )
        distribution_by_commodity = list(
            DistributionItem.objects.filter(distribution__in=dist_qs)
            .values("commodity__name", "commodity__unit")
            .annotate(total_distributed=Sum("quantity_distributed"))
            .order_by("commodity__name")
        )
        grievance_by_status = list(
            grv_qs.values("status").annotate(count=Count("id")).order_by("status")
        )

        return Response(
            {
                "role": role,
                "current_month": current_month,
                "kpis": {
                    "total_beneficiaries": ben_qs.count(),
                    "approved_beneficiaries": ben_qs.filter(
                        approval_status="APPROVED"
                    ).count(),
                    "total_ration_cards": card_qs.count(),
                    "active_ration_cards": card_qs.filter(status="ACTIVE").count(),
                    "total_districts": District.objects.count(),
                    "total_shops": shop_qs.count(),
                    "total_warehouses": wh_qs.count(),
                    "total_commodities": Commodity.objects.filter(
                        is_active=True
                    ).count(),
                    "total_distributions": dist_qs.count(),
                    "today_distributions": dist_qs.filter(
                        created_at__date=today
                    ).count(),
                    "pending_grievances": grv_qs.exclude(
                        status__in=["RESOLVED", "REJECTED"]
                    ).count(),
                    "pending_stock_requests": req_qs.filter(status="PENDING").count(),
                    "total_warehouse_stock": float(
                        wh_inv_qs.aggregate(total=Sum("quantity_available"))["total"]
                        or 0
                    ),
                    "total_shop_stock": float(
                        shop_inv_qs.aggregate(total=Sum("quantity_available"))["total"]
                        or 0
                    ),
                    "total_inspections": Inspection.objects.count(),
                    "monthly_entitlements": MonthlyEntitlement.objects.filter(
                        period_month=current_month
                    ).count(),
                },
                "charts": {
                    "warehouse_stock_by_commodity": [
                        {
                            "commodity": row["commodity__name"],
                            "unit": row["commodity__unit"],
                            "quantity": float(row["total_qty"] or 0),
                        }
                        for row in commodity_stock
                    ],
                    "distribution_by_commodity": [
                        {
                            "commodity": row["commodity__name"],
                            "unit": row["commodity__unit"],
                            "quantity": float(row["total_distributed"] or 0),
                        }
                        for row in distribution_by_commodity
                    ],
                    "grievances_by_status": grievance_by_status,
                },
            }
        )


class ExportDistributionReportView(APIView):
    """Export distribution operational report as CSV, XLSX, or PDF."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        fmt = request.query_params.get("export_format", "csv").lower()
        qs = Distribution.objects.select_related(
            "shop", "beneficiary", "entitlement"
        ).order_by("-created_at")[:500]

        rows = [
            [
                d.transaction_reference,
                d.shop.shop_code,
                d.beneficiary.beneficiary_code,
                d.beneficiary.full_name,
                d.entitlement.period_month,
                str(d.total_amount),
                d.status,
                d.created_at.strftime("%Y-%m-%d %H:%M"),
            ]
            for d in qs
        ]
        headers = [
            "Reference",
            "Shop Code",
            "Beneficiary Code",
            "Beneficiary Name",
            "Month",
            "Amount (INR)",
            "Status",
            "Date",
        ]

        if fmt == "xlsx":
            wb = Workbook()
            ws = wb.active
            ws.title = "Distributions"
            ws.append(headers)
            for row in rows:
                ws.append(row)
            buf = io.BytesIO()
            wb.save(buf)
            buf.seek(0)
            resp = HttpResponse(
                buf.getvalue(),
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            resp["Content-Disposition"] = (
                'attachment; filename="rationtrack_distributions.xlsx"'
            )
            return resp

        if fmt == "pdf":
            buf = io.BytesIO()
            p = canvas.Canvas(buf, pagesize=letter)
            p.setFont("Helvetica-Bold", 14)
            p.drawString(40, 750, "RationTrack PDS - Distribution Report")
            p.setFont("Helvetica", 9)
            y = 720
            p.drawString(40, y, " | ".join(headers[:6]))
            y -= 18
            for row in rows[:35]:
                p.drawString(40, y, " | ".join(row[:6]))
                y -= 15
                if y < 50:
                    p.showPage()
                    y = 750
            p.save()
            buf.seek(0)
            resp = HttpResponse(buf.getvalue(), content_type="application/pdf")
            resp["Content-Disposition"] = (
                'attachment; filename="rationtrack_distributions.pdf"'
            )
            return resp

        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = (
            'attachment; filename="rationtrack_distributions.csv"'
        )
        writer = csv.writer(resp)
        writer.writerow(headers)
        writer.writerows(rows)
        return resp
