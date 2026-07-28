from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from core.mixins import admin_required, visible_tickets_queryset
from inventory.forms import TicketPartUsageForm
from inventory.services import consume_part_for_ticket

from .forms import TicketAssignForm, TicketCostForm, TicketCreateForm, TicketFilterForm, TicketStatusNoteForm
from .models import Ticket
from .services import assign_ticket, change_ticket_status, notify_new_ticket


@login_required
def ticket_list(request):
    qs = Ticket.objects.select_related("site", "assigned_technician", "assigned_contractor", "equipment")
    qs = visible_tickets_queryset(request.user, qs)

    form = TicketFilterForm(request.GET or None)
    if form.is_valid():
        cd = form.cleaned_data
        if cd.get("q"):
            qs = qs.filter(description__icontains=cd["q"])
        if cd.get("site") and request.user.is_admin_role:
            qs = qs.filter(site=cd["site"])
        if cd.get("status"):
            qs = qs.filter(status=cd["status"])
        if cd.get("priority"):
            qs = qs.filter(priority=cd["priority"])
        if cd.get("technician"):
            qs = qs.filter(assigned_technician=cd["technician"])
        if cd.get("equipment"):
            qs = qs.filter(equipment=cd["equipment"])

    return render(request, "tickets/ticket_list.html", {
        "tickets": qs.order_by("-created_at"),
        "filter_form": form,
    })


@login_required
def ticket_create(request):
    if request.method == "POST":
        form = TicketCreateForm(request.POST, user=request.user)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.requester = request.user
            if not ticket.requester_name:
                ticket.requester_name = request.user.get_full_name() or request.user.username
            ticket.save()
            notify_new_ticket(ticket)
            messages.success(request, f"تم إرسال التذكرة بنجاح. الرقم المرجعي: {ticket.reference_number}")
            return redirect("tickets:ticket_detail", pk=ticket.pk)
    else:
        form = TicketCreateForm(user=request.user)
    return render(request, "tickets/ticket_form.html", {"form": form})


@login_required
def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket.objects.select_related(
        "site", "requester", "equipment", "assigned_technician", "assigned_contractor",
    ), pk=pk)
    if not request.user.is_admin_role and request.user.site_id != ticket.site_id:
        raise PermissionDenied("لا يمكنك عرض تذاكر فرع/مصنع آخر.")

    context = {
        "ticket": ticket,
        "history": ticket.history.select_related("changed_by").all(),
        "part_usages": ticket.part_usages.select_related("spare_part").all(),
        "status_choices": Ticket.Status.choices,
    }
    if request.user.is_admin_role:
        context["assign_form"] = TicketAssignForm(initial={
            "technician": ticket.assigned_technician_id, "contractor": ticket.assigned_contractor_id,
        })
        context["cost_form"] = TicketCostForm(instance=ticket)
        context["status_note_form"] = TicketStatusNoteForm()
        context["part_usage_form"] = TicketPartUsageForm()
    return render(request, "tickets/ticket_detail.html", context)


@admin_required
def ticket_assign(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if request.method == "POST":
        form = TicketAssignForm(request.POST)
        if form.is_valid():
            assign_ticket(
                ticket,
                technician=form.cleaned_data.get("technician"),
                contractor=form.cleaned_data.get("contractor"),
                user=request.user,
                note=form.cleaned_data.get("note", ""),
            )
            messages.success(request, "تم تحديث التكليف.")
        else:
            messages.error(request, "تعذّر حفظ التعيين، يرجى مراجعة الحقول.")
    return redirect("tickets:ticket_detail", pk=pk)


@admin_required
def ticket_change_status(request, pk, new_status):
    ticket = get_object_or_404(Ticket, pk=pk)
    valid_values = dict(Ticket.Status.choices)
    if new_status not in valid_values:
        messages.error(request, "حالة غير صالحة.")
        return redirect("tickets:ticket_detail", pk=pk)
    note = ""
    if request.method == "POST":
        form = TicketStatusNoteForm(request.POST)
        if form.is_valid():
            note = form.cleaned_data.get("note", "")
    change_ticket_status(ticket, new_status, request.user, note)
    messages.success(request, f"تم تحديث حالة التذكرة إلى: {valid_values[new_status]}")
    return redirect("tickets:ticket_detail", pk=pk)


@admin_required
def ticket_update_cost(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if request.method == "POST":
        form = TicketCostForm(request.POST, instance=ticket)
        if form.is_valid():
            form.save()
            messages.success(request, "تم حفظ بيانات التكلفة والتقييم.")
        else:
            messages.error(request, "تعذّر الحفظ، يرجى مراجعة الحقول.")
    return redirect("tickets:ticket_detail", pk=pk)


@admin_required
def ticket_add_part_usage(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if request.method == "POST":
        form = TicketPartUsageForm(request.POST)
        if form.is_valid():
            try:
                consume_part_for_ticket(
                    ticket=ticket,
                    spare_part=form.cleaned_data["spare_part"],
                    quantity=form.cleaned_data["quantity"],
                    user=request.user,
                )
                ticket.used_parts = True
                ticket.save(update_fields=["used_parts"])
                messages.success(request, "تم تسجيل استهلاك القطعة من المخزون.")
            except ValueError as exc:
                messages.error(request, str(exc))
        else:
            messages.error(request, "تعذّر تسجيل القطعة، يرجى مراجعة الحقول.")
    return redirect("tickets:ticket_detail", pk=pk)
