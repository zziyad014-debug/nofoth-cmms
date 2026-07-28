from django.contrib import messages
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from core.mixins import admin_required

from .forms import CustodyExpenseForm, CustodyPeriodForm, MaintenanceInvoiceForm
from .models import CustodyExpense, CustodyPeriod, MaintenanceInvoice


@admin_required
def period_list(request):
    periods = CustodyPeriod.objects.all()
    return render(request, "custody/period_list.html", {"periods": periods})


@admin_required
def period_create(request):
    if request.method == "POST":
        form = CustodyPeriodForm(request.POST)
        if form.is_valid():
            period = form.save(commit=False)
            period.opened_by = request.user
            period.save()
            messages.success(request, f"تم فتح عهدة جديدة «{period.name}».")
            return redirect("custody:period_list")
    else:
        form = CustodyPeriodForm(initial={"name": f"عهدة {timezone.now().strftime('%Y-%m')}"})
    return render(request, "custody/period_form.html", {"form": form, "title": "فتح دورة عهدة جديدة"})


@admin_required
def period_detail(request, pk):
    period = get_object_or_404(CustodyPeriod, pk=pk)
    expenses = period.expenses.select_related("site", "ticket").order_by("-created_at")
    by_type = expenses.values("expense_type").annotate(total=Sum("amount")).order_by("-total")
    return render(request, "custody/period_detail.html", {"period": period, "expenses": expenses, "by_type": by_type})


@admin_required
def expense_create(request):
    if request.method == "POST":
        form = CustodyExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.created_by = request.user
            expense.save()
            messages.success(request, f"تم تسجيل سند الصرف «{expense.voucher_number}».")
            return redirect("custody:expense_print", pk=expense.pk)
    else:
        initial = {}
        ticket_id = request.GET.get("ticket")
        if ticket_id:
            from tickets.models import Ticket
            ticket = Ticket.objects.filter(pk=ticket_id).first()
            if ticket:
                initial = {"ticket": ticket.pk, "site": ticket.site_id, "amount": ticket.repair_cost}
        form = CustodyExpenseForm(initial=initial)
    return render(request, "custody/expense_form.html", {"form": form, "title": "تسجيل سند صرف من العهدة"})


@admin_required
def expense_print(request, pk):
    expense = get_object_or_404(CustodyExpense, pk=pk)
    return render(request, "custody/expense_print.html", {"expense": expense})


@admin_required
def invoice_create(request):
    if request.method == "POST":
        form = MaintenanceInvoiceForm(request.POST)
        if form.is_valid():
            invoice = form.save(commit=False)
            invoice.issued_by = request.user
            invoice.save()
            messages.success(request, f"تم إصدار الفاتورة «{invoice.invoice_number}».")
            return redirect("custody:invoice_print", pk=invoice.pk)
    else:
        initial = {}
        ticket_id = request.GET.get("ticket")
        if ticket_id:
            from tickets.models import Ticket
            ticket = Ticket.objects.filter(pk=ticket_id).first()
            if ticket:
                initial = {"ticket": ticket.pk, "billed_site": ticket.site_id, "amount": ticket.repair_cost}
        form = MaintenanceInvoiceForm(initial=initial)
    return render(request, "custody/invoice_form.html", {"form": form, "title": "إصدار فاتورة صيانة"})


@admin_required
def invoice_print(request, pk):
    invoice = get_object_or_404(MaintenanceInvoice, pk=pk)
    return render(request, "custody/invoice_print.html", {"invoice": invoice})


@admin_required
def monthly_report(request):
    year = int(request.GET.get("year", timezone.now().year))
    month = int(request.GET.get("month", timezone.now().month))

    expenses = CustodyExpense.objects.filter(created_at__year=year, created_at__month=month)
    by_type = expenses.values("expense_type").annotate(total=Sum("amount")).order_by("-total")
    by_site = expenses.values("site__name").annotate(total=Sum("amount")).order_by("-total")
    total = expenses.aggregate(total=Sum("amount"))["total"] or 0

    return render(request, "custody/monthly_report.html", {
        "year": year, "month": month, "expenses": expenses.select_related("site", "ticket"),
        "by_type": by_type, "by_site": by_site, "total": total,
    })
