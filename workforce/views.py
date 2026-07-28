from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from core.mixins import admin_required

from .forms import ContractorForm, TechnicianForm
from .models import Contractor, Specialty, Technician


@admin_required
def technician_list(request):
    technicians = Technician.objects.select_related("base_site").order_by("name")
    return render(request, "workforce/technician_list.html", {"technicians": technicians})


@admin_required
def technician_detail(request, pk):
    technician = get_object_or_404(Technician, pk=pk)
    stats = technician.performance_stats()
    recent = technician.tickets.order_by("-created_at")[:20]
    return render(request, "workforce/technician_detail.html", {
        "technician": technician, "stats": stats, "recent_tickets": recent,
    })


@admin_required
def technician_create(request):
    if request.method == "POST":
        form = TechnicianForm(request.POST)
        if form.is_valid():
            tech = form.save()
            messages.success(request, f"تمت إضافة الفني «{tech.name}».")
            return redirect("workforce:technician_list")
    else:
        form = TechnicianForm()
    return render(request, "workforce/technician_form.html", {"form": form, "title": "إضافة فني داخلي"})


@admin_required
def technician_update(request, pk):
    technician = get_object_or_404(Technician, pk=pk)
    if request.method == "POST":
        form = TechnicianForm(request.POST, instance=technician)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث بيانات الفني.")
            return redirect("workforce:technician_list")
    else:
        form = TechnicianForm(instance=technician)
    return render(request, "workforce/technician_form.html", {"form": form, "title": f"تعديل: {technician.name}"})


@admin_required
def technician_delete(request, pk):
    technician = get_object_or_404(Technician, pk=pk)
    if request.method == "POST":
        name = technician.name
        technician.delete()
        messages.success(request, f"تم حذف الفني «{name}».")
        return redirect("workforce:technician_list")
    return render(request, "workforce/confirm_delete.html", {"object": technician, "type_label": "الفني"})


@admin_required
def contractor_list(request):
    contractors = Contractor.objects.select_related("region").order_by("specialty", "company_name")
    specialty = request.GET.get("specialty", "")
    region_id = request.GET.get("region", "")
    if specialty:
        contractors = contractors.filter(specialty=specialty)
    if region_id:
        contractors = contractors.filter(region_id=region_id)
    from locations.models import Region
    return render(request, "workforce/contractor_list.html", {
        "contractors": contractors,
        "specialty_choices": Specialty.choices,
        "regions": Region.objects.all(),
        "selected_specialty": specialty,
        "selected_region": region_id,
    })


@admin_required
def contractor_detail(request, pk):
    contractor = get_object_or_404(Contractor, pk=pk)
    stats = contractor.performance_stats()
    recent = contractor.tickets.order_by("-created_at")[:20]
    return render(request, "workforce/contractor_detail.html", {
        "contractor": contractor, "stats": stats, "recent_tickets": recent,
    })


@admin_required
def contractor_create(request):
    if request.method == "POST":
        form = ContractorForm(request.POST)
        if form.is_valid():
            contractor = form.save()
            messages.success(request, f"تمت إضافة المقاول «{contractor.company_name}».")
            return redirect("workforce:contractor_list")
    else:
        form = ContractorForm()
    return render(request, "workforce/contractor_form.html", {"form": form, "title": "إضافة مقاول معتمد"})


@admin_required
def contractor_update(request, pk):
    contractor = get_object_or_404(Contractor, pk=pk)
    if request.method == "POST":
        form = ContractorForm(request.POST, instance=contractor)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث بيانات المقاول.")
            return redirect("workforce:contractor_list")
    else:
        form = ContractorForm(instance=contractor)
    return render(request, "workforce/contractor_form.html", {"form": form, "title": f"تعديل: {contractor.company_name}"})


@admin_required
def contractor_delete(request, pk):
    contractor = get_object_or_404(Contractor, pk=pk)
    if request.method == "POST":
        name = contractor.company_name
        contractor.delete()
        messages.success(request, f"تم حذف المقاول «{name}».")
        return redirect("workforce:contractor_list")
    return render(request, "workforce/confirm_delete.html", {"object": contractor, "type_label": "المقاول"})
