import csv

from django.db.models import Count, Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from assets.models import Equipment
from core.mixins import admin_required
from locations.models import Site
from tickets.models import Ticket
from workforce.models import Contractor, Technician


@admin_required
def branch_report(request):
    sites = Site.objects.annotate(
        tickets_count=Count("tickets"),
        total_cost=Sum("tickets__repair_cost"),
    ).order_by("-tickets_count")
    return render(request, "reports/branch_report.html", {"sites": sites})


@admin_required
def technician_report(request):
    technicians = Technician.objects.all()
    tech_rows = [{"technician": t, "stats": t.performance_stats()} for t in technicians]
    tech_rows.sort(key=lambda r: r["stats"]["completed"], reverse=True)

    contractors = Contractor.objects.all()
    contractor_rows = [{"contractor": c, "stats": c.performance_stats()} for c in contractors]
    contractor_rows.sort(key=lambda r: r["stats"]["completed"], reverse=True)

    return render(request, "reports/technician_report.html", {
        "tech_rows": tech_rows, "contractor_rows": contractor_rows,
    })


@admin_required
def equipment_report(request):
    equipment = Equipment.objects.annotate(
        tickets_count=Count("tickets"),
        total_cost=Sum("tickets__repair_cost"),
    ).filter(tickets_count__gt=0).order_by("-tickets_count")
    return render(request, "reports/equipment_report.html", {"equipment": equipment})


@admin_required
def monthly_summary(request):
    year = int(request.GET.get("year", timezone.now().year))
    month = int(request.GET.get("month", timezone.now().month))

    tickets = Ticket.objects.filter(created_at__year=year, created_at__month=month)
    completed = tickets.filter(status=Ticket.Status.COMPLETED)

    by_priority = tickets.values("priority").annotate(count=Count("id"), total=Sum("repair_cost"))
    by_fault_type = tickets.values("fault_type").annotate(count=Count("id"), total=Sum("repair_cost"))
    by_site = tickets.values("site__name").annotate(count=Count("id"), total=Sum("repair_cost")).order_by("-total")

    total_cost = completed.aggregate(total=Sum("repair_cost"))["total"] or 0

    return render(request, "reports/monthly_summary.html", {
        "year": year, "month": month,
        "tickets_count": tickets.count(),
        "completed_count": completed.count(),
        "total_cost": total_cost,
        "by_priority": by_priority, "by_fault_type": by_fault_type, "by_site": by_site,
    })


@admin_required
def export_tickets_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8-sig")
    response["Content-Disposition"] = 'attachment; filename="tickets_export.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "الرقم المرجعي", "الفرع/الموقع", "نوع العطل", "الأولوية", "الحالة",
        "الفني/المقاول", "تكلفة الإصلاح", "تاريخ الإنشاء", "تاريخ الإكمال",
    ])
    qs = Ticket.objects.select_related("site").order_by("-created_at")
    for t in qs:
        writer.writerow([
            t.reference_number, str(t.site), t.get_fault_type_display(), t.get_priority_display(),
            t.get_status_display(), t.assignee_display, t.repair_cost,
            t.created_at.strftime("%Y-%m-%d %H:%M"), t.completed_at.strftime("%Y-%m-%d %H:%M") if t.completed_at else "",
        ])
    return response


@admin_required
def export_tickets_xlsx(request):
    try:
        from openpyxl import Workbook
    except ImportError:
        return HttpResponse(
            "حزمة openpyxl غير مثبتة على الخادم. يرجى تثبيت المتطلبات عبر: pip install -r requirements.txt",
            status=500,
        )

    wb = Workbook()
    ws = wb.active
    ws.title = "تذاكر الصيانة"
    ws.sheet_view.rightToLeft = True
    headers = [
        "الرقم المرجعي", "الفرع/الموقع", "نوع العطل", "الأولوية", "الحالة",
        "الفني/المقاول", "تكلفة الإصلاح", "تاريخ الإنشاء", "تاريخ الإكمال",
    ]
    ws.append(headers)
    qs = Ticket.objects.select_related("site").order_by("-created_at")
    for t in qs:
        ws.append([
            t.reference_number, str(t.site), t.get_fault_type_display(), t.get_priority_display(),
            t.get_status_display(), t.assignee_display, float(t.repair_cost),
            t.created_at.strftime("%Y-%m-%d %H:%M"), t.completed_at.strftime("%Y-%m-%d %H:%M") if t.completed_at else "",
        ])

    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = 'attachment; filename="tickets_export.xlsx"'
    wb.save(response)
    return response
